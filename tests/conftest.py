"""Configura un entorno de prueba aislado: sin base de datos real (Q e _insertar se reemplazan por dobles)."""

import os
import sys

import pandas as pd
import pytest

if os.environ.get("ELITE_DB") != "1":  # sin base real: valores ficticios
    os.environ.update(MSSQL_HOST="prueba", MSSQL_PORT="1", MSSQL_APP_USER="app", MSSQL_APP_PASSWORD="x", APP_SECRET="clave-de-prueba")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import servidor  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402

HASH = generate_password_hash("clave-test")


class BaseFalsa:
    """Responde a las consultas que usan los endpoints probados y guarda los INSERT."""

    def __init__(self):
        self.insertados = []

    def Q(self, sql, params=None, name=None):
        if "FROM usuarios WHERE usuario" in sql:
            roles = {"encargado": ("encargado", 1), "vendedor": ("vendedor", 1), "gerente": ("gerente", None), "admin": ("admin", None), "compras": ("compras", None)}
            if params[0] not in roles:
                return pd.DataFrame()
            rol, st = roles[params[0]]
            return pd.DataFrame([dict(usuario=params[0], clave_hash=HASH, rol=rol, nombre="Test", store_id=st, staff_id=None)])
        if "FROM products_catalog WHERE product_id" in sql:
            return pd.DataFrame([dict(n=1 if params[0] == 10 else 0)])
        if "products_catalog WHERE sku_code LIKE" in sql:
            return pd.DataFrame([dict(product_id=10, sku_code="SKU-1", product_name="<b>Silla</b>")])
        if sql.startswith("SELECT 1"):
            return pd.DataFrame([dict(ok=1)])
        raise AssertionError("consulta no prevista: " + sql[:60])

    def insertar(self, sql, vals):
        self.insertados.append((sql, vals))


@pytest.fixture
def base(monkeypatch):
    b = BaseFalsa()
    monkeypatch.setattr(servidor, "Q", b.Q)
    monkeypatch.setattr(servidor, "_insertar", b.insertar)
    servidor.INTENTOS.fallos.clear()
    return b


@pytest.fixture
def cliente(base):
    servidor.app.config["TESTING"] = True
    return servidor.app.test_client()


def entrar(cliente, usuario):
    r = cliente.post("/api/login", json=dict(usuario=usuario, clave="clave-test"))
    assert r.status_code == 200
    cliente.environ_base["HTTP_X_CSRF_TOKEN"] = r.get_json()["csrf"]
    return r
