"""Pruebas unitarias de los tableros por rol (RF-06) con datos controlados, sin base de datos.
Verifican la lógica de negocio que hace el servidor sobre los resultados SQL (metas, clientes a llamar, exactitud)."""

import pandas as pd
import pytest

import servidor
from conftest import entrar

M = [202511, 202512]
DATOS = [  # (fragmento único del SQL, tabla que devuelve)
    ("COUNT(*) n FROM TPS_Elite_Retail.dbo.staff_records", pd.DataFrame({"n": [4]})),
    ("m.meta_ventas/%s meta", pd.DataFrame({"tiempo_key": M, "meta": [100.0, 200.0]})),
    (
        "COUNT(DISTINCT cliente_key) clientes FROM fact_ventas f\n",
        pd.DataFrame({"tiempo_key": M, "ventas": [90.0, 250.0], "facturas": [3, 5], "clientes": [2, 4]}),
    ),
    (
        "TOP 300 c.customer_id",
        pd.DataFrame(
            {
                "customer_id": [1, 2, 3],
                "country": ["UK"] * 3,
                "nivel": ["Gold"] * 3,
                "ultima": ["2025-12-30", "2025-09-01", "2025-10-31"],
                "compras": [5, 2, 1],
                "total": [10.0, 50.0, 30.0],
            }
        ),
    ),
    (
        "TOP 10 p.sku_code, p.product_name, SUM(quantity) unidades, SUM",
        pd.DataFrame({"sku_code": ["A"], "product_name": ["Silla"], "unidades": [3], "ventas": [9.0]}),
    ),
    (
        "SUM(gross_margin) margen FROM fact_ventas f JOIN dim_tienda",
        pd.DataFrame({"tiempo_key": M, "ventas": [80.0, 120.0], "margen": [20.0, 30.0]}),
    ),
    ("meta_ventas meta FROM fact_metas m", pd.DataFrame({"tiempo_key": M, "meta": [100.0, 100.0]})),
    ("FROM fact_devoluciones d", pd.DataFrame({"sku_code": ["A"], "product_name": ["Silla"], "unidades": [1], "importe": [5.0]})),
    ("unidades_90d", pd.DataFrame({"sku_code": ["A"], "product_name": ["Silla"], "unidades_90d": [13], "por_semana": [1.0]})),
    (
        "FROM inventario_conteos i",
        pd.DataFrame(
            {
                "conteo_id": [1, 2, 3, 4],
                "fecha": ["2025-12-01"] * 4,
                "sku_code": ["A"] * 4,
                "product_name": ["Silla"] * 4,
                "stock_sistema": [5] * 4,
                "stock_contado": [5, 5, 5, 4],
                "diferencia": [0, 0, 0, -1],
                "registrado_por": ["encargado"] * 4,
            }
        ),
    ),
    (
        "FROM devoluciones_registradas d\n",
        pd.DataFrame(columns=["devolucion_id", "fecha", "sku_code", "product_name", "quantity", "motivo", "registrado_por"]),
    ),
    ("SELECT store_name FROM dim_tienda", pd.DataFrame({"store_name": ["Elite Retail - East Jamesbury"]})),
    ("pr.company_name proveedor", pd.DataFrame({"proveedor": ["P1"], "ventas": [10.0], "costo": [4.0], "margen": [6.0], "productos": [2]})),
    ("p.category_name categoria", pd.DataFrame({"categoria": ["Sillas"], "ventas": [10.0], "margen": [6.0], "unidades": [3]})),
    ("ult_90", pd.DataFrame({"sku_code": ["A"], "product_name": ["Silla"], "ult_90": [150], "prev_90": [120]})),
    (
        "SUM(gross_margin) margen FROM fact_ventas GROUP BY",
        pd.DataFrame({"tiempo_key": M, "ventas": [80.0, 120.0], "margen": [20.0, 30.0]}),
    ),
    ("SUM(meta_ventas) meta FROM fact_metas GROUP BY", pd.DataFrame({"tiempo_key": [202512], "meta": [150.0]})),
    (
        "t.store_name mercado",
        pd.DataFrame({"mercado": ["X"], "ventas": [10.0], "facturas": [1], "clientes": [1], "m2": [100], "por_m2": [0.1]}),
    ),
    (
        "FROM etl_bitacora",
        pd.DataFrame(
            {
                "carga_id": [1],
                "inicio": ["2025-12-31 02:00:00"],
                "segundos": [33],
                "estado": ["OK"],
                "filas_leidas": [10],
                "filas_cargadas": [9],
                "filas_rechazadas": [1],
                "mensaje": ["ok"],
            }
        ),
    ),
    ("FROM etl_rechazos", pd.DataFrame({"motivo": ["cantidad <= 0"], "accion": ["RECHAZADA"], "filas": [1]})),
    ("FROM sys.tables", pd.DataFrame({"tabla": ["fact_ventas"], "filas": [10]})),
    ("SELECT usuario, rol, nombre FROM usuarios", pd.DataFrame({"usuario": ["admin"], "rol": ["admin"], "nombre": ["Admin"]})),
    ("conteo_id NOT IN", pd.DataFrame({"conteos": [2], "devoluciones": [0]})),
]


@pytest.fixture
def tableros(base, monkeypatch):
    login = base.Q

    def q(sql, params=None, name=None):
        for frag, df in DATOS:
            if frag in sql:
                return df.copy()
        return login(sql, params, name)

    monkeypatch.setattr(servidor, "Q", q)


def test_vendedor_meta_y_clientes_a_llamar(cliente, tableros):
    entrar(cliente, "vendedor")
    d = cliente.get("/api/vendedor").get_json()
    assert d["actual"] == {"ventas": 250.0, "meta": 200.0, "facturas": 5, "clientes": 4}  # meta de la tienda repartida
    assert [c["customer_id"] for c in d["llamar"]] == [2, 3]  # >60 días sin comprar, de mayor a menor gasto
    assert d["clientes_top"][0]["dias_sin_comprar"] == 1


def test_encargado_exactitud_y_meta(cliente, tableros):
    entrar(cliente, "encargado")
    d = cliente.get("/api/encargado").get_json()
    assert d["exactitud"] == 75.0  # 3 de 4 conteos sin diferencia
    assert d["mercado"] == "Elite Retail - East Jamesbury" and d["mes"][-1]["meta"] == 100.0
    assert d["devoluciones_registradas"] == []


def test_compras_combina_sql_y_modelos(cliente, tableros):
    entrar(cliente, "gerente")  # el gerente puede ver todos los tableros
    d = cliente.get("/api/compras").get_json()
    assert d["proveedores"][0]["margen"] == 6.0
    assert {"regresion_precio", "optimizacion", "inactivos", "escenario"} <= d.keys()


def test_gerente_une_ventas_con_meta(cliente, tableros):
    entrar(cliente, "gerente")
    d = cliente.get("/api/gerente").get_json()
    assert d["mes"][0]["meta"] is None and d["mes"][1]["meta"] == 150.0  # mes sin meta queda vacío, no inventado
    assert "kpis" in d["r"] and d["mercados"][0]["mercado"] == "X"


def test_admin_estado_del_sistema(cliente, tableros):
    entrar(cliente, "admin")
    d = cliente.get("/api/admin").get_json()
    assert d["pendientes"] == {"conteos": 2, "devoluciones": 0}
    assert d["bitacora"][0]["estado"] == "OK" and d["rechazos"][0]["accion"] == "RECHAZADA"
