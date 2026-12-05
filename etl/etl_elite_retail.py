"""ETL automatizado TPS_Elite_Retail -> DW_Elite_Retail_Destino (dataset oficial del caso: Elite Retail Transaction Dataset - UK).

Equivale a un paquete SSIS programado con SQL Agent; todo se ejecuta "set-based" dentro de SQL Server.
Pasos: 1) crear DW si no existe  2) dimensiones tipo 1 (MERGE)  3) validar calidad: rechazar o marcar con advertencia
       4) hechos de venta INCREMENTALES (solo txn_id nuevos)  5) devoluciones e inventario registrados en tienda  6) metas  7) bitácora
Ejecutar:  .venv/bin/python etl/etl_elite_retail.py
Programar cada noche 02:00 (cron de macOS):  0 2 * * * cd <carpeta> && .venv/bin/python etl/etl_elite_retail.py
"""

import os
import sys
import pymssql

BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, f"{BASE}/app")
from seguridad import ETL_REQUERIDAS, cargar_config  # noqa: E402

env = cargar_config(f"{BASE}/.env", ETL_REQUERIDAS)  # variables de entorno primero, .env como respaldo


def conn(db):
    return pymssql.connect(
        server=env["MSSQL_HOST"],
        port=env["MSSQL_PORT"],
        user=env["MSSQL_ETL_USER"],
        password=env["MSSQL_ETL_PASSWORD"],
        database=db,
        autocommit=True,
    )


PASOS = {
    "dimensiones": """
MERGE dbo.dim_cliente t USING T.dbo.customers_master s ON t.customer_id=s.customer_id
 WHEN MATCHED THEN UPDATE SET full_name=CONCAT(s.first_name,' ',s.last_name), email=s.email, phone=s.phone, city=s.city, postcode=s.postcode, loyalty_tier_name=s.loyalty_tier
 WHEN NOT MATCHED THEN INSERT(customer_id, full_name, email, phone, date_of_birth, gender, street_address, city, postcode, country, loyalty_tier_name, registration_date)
  VALUES(s.customer_id, CONCAT(s.first_name,' ',s.last_name), s.email, s.phone, s.date_of_birth, s.gender, s.street_address, s.city, s.postcode, s.country, s.loyalty_tier, s.registration_date);
MERGE dbo.dim_producto t USING (SELECT p.*, k.category_name, k.department, k.manager_name FROM T.dbo.products_catalog p JOIN T.dbo.product_categories k ON k.category_id=p.category_id) s
 ON t.product_id=s.product_id
 WHEN MATCHED THEN UPDATE SET product_name=s.product_name, is_active=s.is_active, reorder_level=s.reorder_level, category_name=s.category_name
 WHEN NOT MATCHED THEN INSERT(product_id, product_name, sku_code, brand, color, material, weight_kg, reorder_level, is_active, category_name, department, category_manager)
  VALUES(s.product_id, s.product_name, s.sku_code, s.brand, s.color, s.material, s.weight_kg, s.reorder_level, s.is_active, s.category_name, s.department, s.manager_name);
MERGE dbo.dim_proveedor t USING T.dbo.supplier_directory s ON t.supplier_id=s.supplier_id
 WHEN MATCHED THEN UPDATE SET company_name=s.company_name, credit_limit=s.credit_limit, payment_terms=s.payment_terms
 WHEN NOT MATCHED THEN INSERT(supplier_id, company_name, contact_person, contact_email, phone_number, address, city, country, credit_limit, payment_terms)
  VALUES(s.supplier_id, s.company_name, s.contact_person, s.contact_email, s.phone_number, s.address, s.city, s.country, s.credit_limit, s.payment_terms);
MERGE dbo.dim_tienda t USING (SELECT s.*, st.staff_name manager_name FROM T.dbo.store_locations s LEFT JOIN T.dbo.staff_records st ON st.staff_id=s.manager_id) s ON t.store_id=s.store_id
 WHEN MATCHED THEN UPDATE SET store_name=s.store_name, store_type=s.store_type, region=s.region, manager_name=s.manager_name
 WHEN NOT MATCHED THEN INSERT(store_id, store_name, store_type, region, manager_name, opening_year, square_footage)
  VALUES(s.store_id, s.store_name, s.store_type, s.region, s.manager_name, s.opening_year, s.square_footage);
MERGE dbo.dim_empleado t USING T.dbo.staff_records s ON t.staff_id=s.staff_id
 WHEN MATCHED THEN UPDATE SET staff_name=s.staff_name, job_title=s.job_title, is_full_time=s.is_full_time
 WHEN NOT MATCHED THEN INSERT(staff_id, staff_name, job_title, hire_date, is_full_time) VALUES(s.staff_id, s.staff_name, s.job_title, s.hire_date, s.is_full_time);
MERGE dbo.dim_metodo_pago t USING (SELECT ROW_NUMBER() OVER(ORDER BY payment_method) id, payment_method FROM (SELECT DISTINCT payment_method FROM T.dbo.sales_raw_oltp) x) s
 ON t.payment_method_name=s.payment_method
 WHEN NOT MATCHED THEN INSERT(payment_method_id, payment_method_name) VALUES(s.id, s.payment_method);
INSERT INTO dbo.dim_tiempo(tiempo_key, mes, nombre_mes, semestre, [año])
SELECT DISTINCT k, k%100, DATENAME(MONTH, DATEFROMPARTS(k/100, k%100, 1)), CASE WHEN k%100<=6 THEN 1 ELSE 2 END, k/100
FROM (SELECT YEAR(event_time)*100+MONTH(event_time) k FROM T.dbo.sales_raw_oltp
      UNION SELECT YEAR(fecha)*100+MONTH(fecha) FROM T.dbo.inventario_conteos UNION SELECT YEAR(fecha)*100+MONTH(fecha) FROM T.dbo.devoluciones_registradas) x
WHERE k NOT IN (SELECT tiempo_key FROM dbo.dim_tiempo);""",
    "clasificar": """
IF OBJECT_ID('tempdb..#nuevas') IS NOT NULL DROP TABLE #nuevas;
SELECT s.*, p.retail_price, p.unit_cost, p.is_active, p.supplier_id, st.store_id staff_store, c.registration_date,
  CASE WHEN s.quantity <= 0 THEN 'Cantidad <= 0'
       WHEN p.product_id IS NULL THEN 'Producto inexistente en el catálogo'
       WHEN c.customer_id IS NULL THEN 'Cliente inexistente'
       WHEN st.staff_id IS NULL THEN 'Empleado inexistente'
       WHEN sl.store_id IS NULL THEN 'Tienda inexistente' ELSE NULL END rechazo
INTO #nuevas FROM T.dbo.sales_raw_oltp s
LEFT JOIN T.dbo.products_catalog p ON p.product_id=s.product_id LEFT JOIN T.dbo.customers_master c ON c.customer_id=s.customer_id
LEFT JOIN T.dbo.staff_records st ON st.staff_id=s.staff_id LEFT JOIN T.dbo.store_locations sl ON sl.store_id=s.store_id
WHERE s.txn_id > @ult;""",
    "calidad": """
INSERT INTO dbo.etl_rechazos(carga_id, tabla_origen, clave_origen, motivo, accion)
SELECT @carga, 'sales_raw_oltp', txn_id, rechazo, 'RECHAZADA' FROM #nuevas WHERE rechazo IS NOT NULL
UNION ALL SELECT @carga, 'sales_raw_oltp', txn_id, 'Empleado de otra tienda registró la venta', 'ADVERTENCIA' FROM #nuevas WHERE rechazo IS NULL AND staff_store<>store_id
UNION ALL SELECT @carga, 'sales_raw_oltp', txn_id, 'Venta anterior al registro del cliente', 'ADVERTENCIA' FROM #nuevas WHERE rechazo IS NULL AND CAST(event_time AS DATE) < registration_date
UNION ALL SELECT @carga, 'sales_raw_oltp', txn_id, 'Venta de producto inactivo', 'ADVERTENCIA' FROM #nuevas WHERE rechazo IS NULL AND is_active=0;
IF @ult = 0
INSERT INTO dbo.etl_rechazos(carga_id, tabla_origen, clave_origen, motivo, accion)
SELECT @carga, 'customers_master', customer_id, 'Email repetido en otro cliente', 'ADVERTENCIA' FROM
 (SELECT customer_id, COUNT(*) OVER(PARTITION BY email) n FROM T.dbo.customers_master) x WHERE n > 1
UNION ALL SELECT @carga, 'store_locations', store_id, 'Gerente (manager_id) no existe en staff_records', 'ADVERTENCIA'
 FROM T.dbo.store_locations s WHERE NOT EXISTS (SELECT 1 FROM T.dbo.staff_records st WHERE st.staff_id=s.manager_id);""",
    "ventas": """
INSERT INTO dbo.fact_ventas(sale_id, sale_detail_id, tiempo_key, cliente_key, producto_key, proveedor_key, tienda_key, empleado_key, metodo_pago_key, quantity, unit_price, unit_cost, fecha_venta)
SELECT n.txn_id, n.txn_id, YEAR(n.event_time)*100+MONTH(n.event_time), c.cliente_key, p.producto_key, pr.proveedor_key, ti.tienda_key, e.empleado_key, mp.metodo_pago_key,
       n.quantity, n.retail_price, n.unit_cost, CAST(n.event_time AS DATE)
FROM #nuevas n
JOIN dbo.dim_cliente c ON c.customer_id=n.customer_id JOIN dbo.dim_producto p ON p.product_id=n.product_id
JOIN dbo.dim_proveedor pr ON pr.supplier_id=n.supplier_id JOIN dbo.dim_tienda ti ON ti.store_id=n.store_id
JOIN dbo.dim_empleado e ON e.staff_id=n.staff_id JOIN dbo.dim_metodo_pago mp ON mp.payment_method_name=n.payment_method
WHERE n.rechazo IS NULL;""",
    "tienda": """
INSERT INTO dbo.fact_devoluciones(origen, origen_id, fecha, tiempo_key, producto_key, tienda_key, quantity, importe, motivo)
SELECT 'app_tienda', d.devolucion_id, d.fecha, YEAR(d.fecha)*100+MONTH(d.fecha), p.producto_key, ti.tienda_key, d.quantity, d.quantity*tp.retail_price, d.motivo
FROM T.dbo.devoluciones_registradas d JOIN T.dbo.products_catalog tp ON tp.product_id=d.product_id
JOIN dbo.dim_producto p ON p.product_id=d.product_id JOIN dbo.dim_tienda ti ON ti.store_id=d.store_id
WHERE NOT EXISTS (SELECT 1 FROM dbo.fact_devoluciones f WHERE f.origen='app_tienda' AND f.origen_id=d.devolucion_id);
INSERT INTO dbo.fact_inventario(conteo_id, fecha, tiempo_key, tienda_key, producto_key, stock_sistema, stock_contado)
SELECT i.conteo_id, i.fecha, YEAR(i.fecha)*100+MONTH(i.fecha), ti.tienda_key, p.producto_key, i.stock_sistema, i.stock_contado
FROM T.dbo.inventario_conteos i JOIN dbo.dim_producto p ON p.product_id=i.product_id JOIN dbo.dim_tienda ti ON ti.store_id=i.store_id
WHERE i.conteo_id NOT IN (SELECT conteo_id FROM dbo.fact_inventario);
MERGE dbo.fact_metas t USING (SELECT m.anio*100+m.mes tk, ti.tienda_key, m.meta_ventas FROM T.dbo.metas m JOIN dbo.dim_tienda ti ON ti.store_id=m.store_id
                              WHERE m.anio*100+m.mes IN (SELECT tiempo_key FROM dbo.dim_tiempo)) s
 ON t.tiempo_key=s.tk AND t.tienda_key=s.tienda_key
 WHEN MATCHED THEN UPDATE SET meta_ventas=s.meta_ventas WHEN NOT MATCHED THEN INSERT VALUES(s.tk, s.tienda_key, s.meta_ventas);""",
}


def main():
    """Carga incremental con el usuario etl_elite (sin sa). El DW lo crea antes datos/preparar_base.py."""
    cur = conn("DW_Elite_Retail_Destino").cursor()
    cur.execute("SELECT ISNULL(MAX(ultimo_line_id),0) FROM dbo.etl_bitacora WHERE estado='OK'")
    ult = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO dbo.etl_bitacora(proceso,inicio,estado) OUTPUT INSERTED.carga_id VALUES('carga_nocturna',SYSDATETIME(),'EN CURSO')"
    )
    carga = cur.fetchone()[0]
    try:
        sql = "SET NOCOUNT ON; DECLARE @ult BIGINT = %d, @carga INT = %d;\n" % (ult, carga)
        sql += "\n".join(PASOS.values()).replace("T.dbo.", "TPS_Elite_Retail.dbo.")
        sql += """
SELECT (SELECT COUNT(*) FROM #nuevas), (SELECT COUNT(*) FROM #nuevas WHERE rechazo IS NULL), (SELECT COUNT(*) FROM #nuevas WHERE rechazo IS NOT NULL),
       (SELECT COUNT(*) FROM dbo.etl_rechazos WHERE carga_id=@carga AND accion='ADVERTENCIA'), (SELECT ISNULL(MAX(txn_id), @ult) FROM #nuevas);"""
        cur.execute(sql)
        leidas, cargadas, rech, adv, maxid = cur.fetchone()
        cur.execute(
            "UPDATE dbo.etl_bitacora SET fin=SYSDATETIME(), estado='OK', filas_leidas=%s, filas_cargadas=%s, filas_rechazadas=%s, ultimo_line_id=%s, mensaje=%s WHERE carga_id=%s",
            (leidas, cargadas, rech, maxid, f"incremental desde txn_id>{ult} · {adv:,} advertencias de calidad", carga),
        )
        print(f"OK carga {carga}: leídas {leidas:,} · cargadas {cargadas:,} · rechazadas {rech:,} · advertencias {adv:,}")
        return carga
    except Exception as e:
        cur.execute("UPDATE dbo.etl_bitacora SET fin=SYSDATETIME(), estado='ERROR', mensaje=%s WHERE carga_id=%s", (str(e)[:4000], carga))
        print("ERROR en la carga:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
