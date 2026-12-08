"""Pruebas de integración de la API con el cliente de Flask (RF-04, RF-07) y cabeceras OWASP."""

from conftest import entrar


def test_login_incorrecto_responde_401_uniforme(cliente):
    r = cliente.post("/api/login", json={"usuario": "gerente", "clave": "mala"})
    assert r.status_code == 401 and r.get_json() == {"codigo": 401, "error": "Usuario o contraseña incorrectos"}


def test_login_bloquea_tras_5_fallos(cliente):
    for _ in range(5):
        cliente.post("/api/login", json={"usuario": "x", "clave": "y"})
    assert cliente.post("/api/login", json={"usuario": "gerente", "clave": "clave-test"}).status_code == 429


def test_sin_sesion_401(cliente):
    assert cliente.get("/api/gerente").status_code == 401


def test_rol_sin_permiso_403(cliente):  # RF-04: autorización verificada en el backend
    entrar(cliente, "compras")
    for ruta in ("/api/gerente", "/api/admin", "/api/decisiones"):
        assert cliente.get(ruta).status_code == 403
    assert cliente.post("/api/admin/etl").status_code == 403


def test_roles_operativos_ya_no_existen(cliente):
    """Un DSS es para quien decide: vendedor y encargado se quitaron (su trabajo es del TPS)."""
    assert cliente.post("/api/login", json={"usuario": "vendedor", "clave": "clave-test"}).status_code == 401
    for ruta in ("/api/vendedor", "/api/encargado", "/api/producto?q=a"):
        assert cliente.get(ruta).status_code == 404


def test_api_v1_y_salud(cliente):
    assert cliente.get("/api/v1/salud").get_json() == {"estado": "ok"}
    entrar(cliente, "compras")
    assert cliente.get("/api/v1/gerente").status_code == 403


def test_cabeceras_de_seguridad_y_cookie(cliente):
    r = entrar(cliente, "gerente")
    assert r.headers["X-Frame-Options"] == "DENY" and "default-src 'self'" in r.headers["Content-Security-Policy"]
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_ruta_inexistente_404_json(cliente):
    r = cliente.get("/api/no-existe")
    assert r.status_code == 404 and r.get_json()["codigo"] == 404


def test_cache_del_dw_y_tps_en_vivo(monkeypatch):
    import pandas as pd

    import servidor

    llamadas = []
    monkeypatch.setattr(servidor, "_leer", lambda sql, p, n: llamadas.append(n) or pd.DataFrame([{"x": 1}]))
    servidor.CACHE.clear()
    servidor.Q("SELECT 1 x")
    servidor.Q("SELECT 1 x")
    servidor.Q("SELECT 1 x", None, "TPS_Elite_Retail")
    servidor.Q("SELECT 1 x", None, "TPS_Elite_Retail")
    servidor.Q("SELECT * FROM etl_bitacora")
    servidor.Q("SELECT * FROM etl_bitacora")
    assert llamadas == [
        "DW_Elite_Retail_Destino",
        "TPS_Elite_Retail",
        "TPS_Elite_Retail",
        "DW_Elite_Retail_Destino",
        "DW_Elite_Retail_Destino",
    ]


def test_escritura_sin_token_csrf_403(cliente, base):  # OWASP A01 (CSRF)
    entrar(cliente, "admin")
    cliente.environ_base.pop("HTTP_X_CSRF_TOKEN")
    r = cliente.post("/api/admin/etl")
    assert r.status_code == 403 and "CSRF" in r.get_json()["error"]
    cliente.environ_base["HTTP_X_CSRF_TOKEN"] = "falso"
    assert cliente.post("/api/admin/etl").status_code == 403


def test_yo_devuelve_token(cliente):
    assert cliente.get("/api/yo").status_code == 401
    token = entrar(cliente, "gerente").get_json()["csrf"]
    assert cliente.get("/api/yo").get_json()["csrf"] == token


def test_cada_rol_solo_lo_suyo(cliente):
    """RF-04 sin herencia: el gerente no entra a admin, ni el admin a gerencia, ni nadie a decisiones salvo el gerente."""
    entrar(cliente, "gerente")
    assert cliente.get("/api/admin").status_code == 403
    assert cliente.post("/api/admin/etl").status_code == 403
    assert cliente.get("/api/compras").status_code == 403
    cliente.post("/api/logout")
    entrar(cliente, "admin")
    assert cliente.get("/api/gerente").status_code == 403
    assert cliente.get("/api/decisiones").status_code == 403
    assert cliente.post("/api/decisiones", json={}).status_code == 403
