"""Pruebas de integración del ETL contra SQL Server real (RF-01, RF-02, RF-03, RNF-03).
Solo corren con ELITE_DB=1 y el contenedor elite_mssql encendido:  ELITE_DB=1 .venv/bin/pytest -m integracion
"""

import os
import subprocess
import sys

import pytest

pytestmark = [pytest.mark.integracion, pytest.mark.skipif(os.environ.get("ELITE_DB") != "1", reason="requiere ELITE_DB=1 y SQL Server")]
RAIZ = os.path.join(os.path.dirname(__file__), "..")


@pytest.fixture(scope="module")
def dw():
    import servidor

    return servidor.Q


def test_etl_idempotente_y_con_bitacora(dw):  # RF-01, RF-03, RNF-03
    p = subprocess.run([sys.executable, f"{RAIZ}/etl/etl_elite_retail.py"], capture_output=True, text=True, timeout=900)  # noqa: S603
    assert p.returncode == 0, p.stderr[-500:]
    ultima = dw("SELECT TOP 1 estado, filas_cargadas FROM etl_bitacora ORDER BY carga_id DESC").iloc[0]
    assert ultima.estado == "OK"
    assert int(ultima.filas_cargadas) == 0  # la re-ejecución no duplica ventas


def test_rechazos_con_motivo(dw):  # RF-02
    r = dw("SELECT accion, COUNT(*) n, SUM(CASE WHEN LEN(motivo)>0 THEN 1 ELSE 0 END) con_motivo FROM etl_rechazos GROUP BY accion")
    assert set(r.accion) <= {"RECHAZADA", "ADVERTENCIA"} and (r.n == r.con_motivo).all()


def test_sin_duplicados_en_hechos(dw):
    assert dw("SELECT COUNT(*) - COUNT(DISTINCT sale_id) d FROM fact_ventas").d[0] == 0


def test_vista_anonima_sin_datos_personales(dw):  # RNF-02
    cols = set(dw("SELECT TOP 0 * FROM v_cliente_anonimo").columns)
    assert not cols & {"full_name", "email", "phone", "street_address", "date_of_birth"}


def _permiso(conexion, objeto, clase, permiso):
    """Consulta el permiso SIN ejecutar la operación (HAS_PERMS_BY_NAME): la prueba nunca modifica datos."""
    cur = conexion.cursor()
    cur.execute("SELECT HAS_PERMS_BY_NAME(%s, %s, %s)", (objeto, clase, permiso))
    return cur.fetchone()[0] == 1


def _usuario(conexion):
    cur = conexion.cursor()
    cur.execute("SELECT SUSER_NAME()")
    return cur.fetchone()[0]


def test_app_usa_usuario_de_minimo_privilegio():  # OWASP A01
    import servidor

    dw, tps = servidor.db(), servidor.db("TPS_Elite_Retail")
    try:
        assert _usuario(dw) == "app_elite"
        assert _permiso(dw, "dbo.fact_ventas", "OBJECT", "SELECT")
        assert not _permiso(dw, "dbo.fact_ventas", "OBJECT", "DELETE")
        assert not _permiso(dw, "DW_Elite_Retail_Destino", "DATABASE", "CREATE TABLE")
        assert _permiso(tps, "dbo.inventario_conteos", "OBJECT", "INSERT")
        assert not _permiso(tps, "dbo.sales_raw_oltp", "OBJECT", "INSERT")
        assert not _permiso(tps, "dbo.customers_master", "OBJECT", "SELECT")  # datos personales
        cur = dw.cursor()
        cur.execute("SELECT HAS_PERMS_BY_NAME('dbo.dim_cliente', 'OBJECT', 'SELECT', 'email', 'COLUMN')")
        assert cur.fetchone()[0] == 0
    finally:
        dw.close()
        tps.close()


def test_etl_usa_usuario_sin_ddl():  # el ETL escribe datos, pero no crea ni borra objetos ni modifica el TPS
    sys.path.insert(0, os.path.join(RAIZ, "etl"))
    import etl_elite_retail as etl

    dw, tps = etl.conn("DW_Elite_Retail_Destino"), etl.conn("TPS_Elite_Retail")
    try:
        assert _usuario(dw) == "etl_elite"
        assert _permiso(dw, "dbo.fact_ventas", "OBJECT", "INSERT")
        assert not _permiso(dw, "DW_Elite_Retail_Destino", "DATABASE", "CREATE TABLE")
        assert not _permiso(dw, "dbo.fact_metas", "OBJECT", "ALTER")
        assert _permiso(tps, "dbo.sales_raw_oltp", "OBJECT", "SELECT")
        assert not _permiso(tps, "dbo.sales_raw_oltp", "OBJECT", "DELETE")
    finally:
        dw.close()
        tps.close()
