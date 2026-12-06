"""Pruebas unitarias de las reglas de validación y seguridad (RF-05, RNF-02)."""

import pytest

from seguridad import MOTIVOS, EntradaInvalida, LimiteIntentos, cargar_config, validar_busqueda, validar_conteo, validar_devolucion


def test_conteo_valido():
    assert validar_conteo({"product_id": "10", "stock_sistema": 5, "stock_contado": 0}) == (10, 5, 0)


@pytest.mark.parametrize(
    "dato",
    [
        None,
        [],
        {},
        {"product_id": 10, "stock_sistema": -1, "stock_contado": 1},
        {"product_id": 0, "stock_sistema": 1, "stock_contado": 1},
        {"product_id": "abc", "stock_sistema": 1, "stock_contado": 1},
        {"product_id": 10, "stock_sistema": 1, "stock_contado": 10**9},
    ],
)
def test_conteo_invalido(dato):
    with pytest.raises(EntradaInvalida):
        validar_conteo(dato)


def test_devolucion_motivo_por_defecto_y_lista_cerrada():
    assert validar_devolucion({"product_id": 3, "quantity": 2}) == (3, 2, MOTIVOS[0])
    with pytest.raises(EntradaInvalida):
        validar_devolucion({"product_id": 3, "quantity": 2, "motivo": "<script>alert(1)</script>"})
    with pytest.raises(EntradaInvalida):
        validar_devolucion({"product_id": 3, "quantity": 0})


def test_busqueda_escapa_comodines_y_limita_largo():
    assert validar_busqueda(" 50%_x ") == "50[%][_]x"
    with pytest.raises(EntradaInvalida):
        validar_busqueda("a" * 51)


def test_limite_de_intentos_bloquea_y_se_libera():
    t = [0.0]
    lim = LimiteIntentos(maximo=3, ventana=60, reloj=lambda: t[0])
    for _ in range(3):
        lim.fallo("ip")
    assert lim.bloqueado("ip")
    t[0] = 61
    assert not lim.bloqueado("ip")


def test_config_exige_variables(tmp_path, monkeypatch):
    for k in ("MSSQL_HOST", "MSSQL_PORT", "MSSQL_SA_PASSWORD", "APP_SECRET"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(RuntimeError, match="APP_SECRET"):
        cargar_config(str(tmp_path / "no_existe.env"))


def test_decision_valida_y_limites():
    from seguridad import validar_decision, validar_estado, EntradaInvalida
    ok = validar_decision({"alternativa": "Consolidar proveedores", "responsable": "Compras", "kpi": "margen_pct", "meta": "76", "fecha_limite": "2026-03-31"})
    assert ok[3] == "margen_pct" and ok[4] == 76.0
    for malo in [{"alternativa": "x", "responsable": "y", "kpi": "hackeo", "meta": 1},
                 {"alternativa": "", "responsable": "y", "kpi": "ticket", "meta": 1},
                 {"alternativa": "x", "responsable": "y", "kpi": "ticket", "meta": "abc"},
                 {"alternativa": "x", "responsable": "y", "kpi": "ticket", "meta": 1, "fecha_limite": "mañana"},
                 {"alternativa": "x" * 201, "responsable": "y", "kpi": "ticket", "meta": 1}]:
        with pytest.raises(EntradaInvalida):
            validar_decision(malo)
    assert validar_estado({"estado": "Hecha", "comentario": "listo"}) == ("Hecha", "listo")
    for malo in [{"alternativa": "x", "responsable": "y", "kpi": "ticket", "meta": "nan"},
                 {"alternativa": "x", "responsable": "y", "kpi": "ticket", "meta": "inf"},
                 {"alternativa": "x", "responsable": "y", "kpi": "ticket", "meta": 1, "fecha_limite": "2026-99-99"},
                 {"alternativa": "x", "responsable": "y", "kpi": "clientes_riesgo", "meta": 1}]:
        with pytest.raises(EntradaInvalida):
            validar_decision(malo)
    with pytest.raises(EntradaInvalida):
        validar_estado({"estado": "Borrada"})


def test_avance_sube_baja_y_se_sale_de_rango():
    import servidor
    assert servidor._avance(100, 120, 110) == (50.0, 50.0)     # indicador que debe subir
    assert servidor._avance(100, 80, 90) == (50.0, 50.0)       # indicador que debe bajar
    assert servidor._avance(100, 120, 90) == (-50.0, 0.0)      # empeoró: se ve el retroceso real
    assert servidor._avance(100, 120, 130) == (150.0, 100.0)   # superó la meta


def test_transiciones_de_estado():
    import servidor
    assert servidor.TRANSICIONES["Aprobada"] == ("En curso", "Descartada")
    assert servidor.TRANSICIONES["Hecha"] == () and servidor.TRANSICIONES["Descartada"] == ()
