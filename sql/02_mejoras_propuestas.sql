/* ELITE RETAIL UK - MEJORAS PROPUESTAS AL DW DESTINO
   Se ejecuta DESPUÉS del script original del docente (01_...). Agrega objetos para cubrir las brechas del diagnóstico:
   H4 fecha diaria · H5 inventario · H6 devoluciones · H7 metas · H8 datos personales · H9 bitácora y rechazos (ISO 22301)
*/
USE DW_Elite_Retail_Destino;
GO
-- H4: el tiempo del diseño es mensual; se agrega la fecha exacta en el hecho (permite análisis diario/semanal)
IF COL_LENGTH('dbo.fact_ventas', 'fecha_venta') IS NULL
    ALTER TABLE dbo.fact_ventas ADD fecha_venta DATE NULL;
GO
-- H9: bitácora de cargas del ETL
IF OBJECT_ID(N'dbo.etl_bitacora', N'U') IS NULL
CREATE TABLE dbo.etl_bitacora (
    carga_id INT IDENTITY(1,1) PRIMARY KEY, proceso NVARCHAR(100) NOT NULL, inicio DATETIME2 NOT NULL, fin DATETIME2 NULL,
    estado NVARCHAR(20) NOT NULL, filas_leidas INT NULL, filas_cargadas INT NULL, filas_rechazadas INT NULL,
    ultimo_line_id BIGINT NULL, mensaje NVARCHAR(4000) NULL);
GO
-- H9: problemas de calidad por fila: rechazadas o cargadas con advertencia (no se pierden: se cuentan y se revisan)
IF OBJECT_ID(N'dbo.etl_rechazos', N'U') IS NULL
CREATE TABLE dbo.etl_rechazos (
    rechazo_id BIGINT IDENTITY(1,1) PRIMARY KEY, carga_id INT NOT NULL, tabla_origen NVARCHAR(100) NOT NULL,
    clave_origen BIGINT NULL, motivo NVARCHAR(200) NOT NULL,
    accion NVARCHAR(30) NOT NULL DEFAULT 'RECHAZADA');  -- RECHAZADA o ADVERTENCIA (se carga pero se marca)
GO
-- H5: inventario contado en tienda vs sistema (lo registra el sistema de la tienda, TPS)
IF OBJECT_ID(N'dbo.fact_inventario', N'U') IS NULL
CREATE TABLE dbo.fact_inventario (
    inventario_key BIGINT IDENTITY(1,1) PRIMARY KEY, conteo_id INT NOT NULL UNIQUE, fecha DATE NOT NULL,
    tiempo_key INT NOT NULL REFERENCES dbo.dim_tiempo(tiempo_key), tienda_key INT NOT NULL REFERENCES dbo.dim_tienda(tienda_key),
    producto_key INT NOT NULL REFERENCES dbo.dim_producto(producto_key), stock_sistema INT NOT NULL, stock_contado INT NOT NULL,
    diferencia AS (stock_contado - stock_sistema) PERSISTED);
GO
-- H6: devoluciones (el hecho de ventas exige quantity > 0 y no las admite)
IF OBJECT_ID(N'dbo.fact_devoluciones', N'U') IS NULL
CREATE TABLE dbo.fact_devoluciones (
    devolucion_key BIGINT IDENTITY(1,1) PRIMARY KEY, origen NVARCHAR(20) NOT NULL, origen_id BIGINT NOT NULL,
    fecha DATE NOT NULL, tiempo_key INT NOT NULL REFERENCES dbo.dim_tiempo(tiempo_key),
    producto_key INT NOT NULL REFERENCES dbo.dim_producto(producto_key), tienda_key INT NOT NULL REFERENCES dbo.dim_tienda(tienda_key),
    quantity INT NOT NULL CHECK (quantity > 0), importe DECIMAL(19,4) NULL, motivo NVARCHAR(150) NULL,
    CONSTRAINT UQ_dev UNIQUE (origen, origen_id));
GO
-- H7: metas de venta por mercado y mes (para medir cumplimiento)
IF OBJECT_ID(N'dbo.fact_metas', N'U') IS NULL
CREATE TABLE dbo.fact_metas (
    tiempo_key INT NOT NULL REFERENCES dbo.dim_tiempo(tiempo_key), tienda_key INT NOT NULL REFERENCES dbo.dim_tienda(tienda_key),
    meta_ventas DECIMAL(19,2) NOT NULL, PRIMARY KEY (tiempo_key, tienda_key));
GO
-- H8: vista sin datos personales para el análisis
CREATE OR ALTER VIEW dbo.v_cliente_anonimo AS
SELECT cliente_key, customer_id, city, country, gender, loyalty_tier_name, registration_date, DATEDIFF(YEAR, date_of_birth, '2025-12-31') AS edad FROM dbo.dim_cliente;
GO
CREATE OR ALTER VIEW dbo.v_ventas AS
SELECT f.sale_id, f.fecha_venta, t.tiempo_key, t.[año], t.mes, ti.tienda_key, ti.store_name, ti.store_type, ti.region, ti.square_footage, mp.payment_method_name, p.producto_key, p.product_name, p.sku_code,
       p.category_name, p.department, pr.company_name AS proveedor, e.empleado_key, e.staff_name, c.cliente_key, c.customer_id,
       c.loyalty_tier_name, f.quantity, f.unit_price, f.unit_cost, f.sales_amount, f.cost_amount, f.gross_margin
FROM dbo.fact_ventas f
JOIN dbo.dim_tiempo t ON t.tiempo_key=f.tiempo_key JOIN dbo.dim_tienda ti ON ti.tienda_key=f.tienda_key
JOIN dbo.dim_producto p ON p.producto_key=f.producto_key JOIN dbo.dim_proveedor pr ON pr.proveedor_key=f.proveedor_key
JOIN dbo.dim_empleado e ON e.empleado_key=f.empleado_key JOIN dbo.dim_cliente c ON c.cliente_key=f.cliente_key
JOIN dbo.dim_metodo_pago mp ON mp.metodo_pago_key=f.metodo_pago_key;
GO
