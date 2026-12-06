"""UMA: cada rol solo recibe sus herramientas (no puede leer datos de otro rol) y responde aunque no haya motores."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import uma  # noqa: E402


def H(rol):
    return uma.Herramientas(dict(usuario="t", rol=rol, nombre="Prueba", store_id=1, staff_id=210), None, {}, {}, None)


def test_vendedor_no_ve_datos_de_gerencia():
    h = H("vendedor")
    assert "clientes_en_riesgo" not in h.disponibles() and "mis_ventas" in h.disponibles()
    assert "error" in h.ejecutar("clientes_en_riesgo", {})


def test_gerente_ve_todas():
    # sin herencia: el gerente ve todo lo suyo, pero no las herramientas personales del vendedor
    assert set(H("gerente").disponibles()) == {n for n, r in uma.Herramientas.ROLES.items() if "gerente" in r}
    assert "mis_ventas" not in H("gerente").disponibles()


def test_herramienta_inexistente():
    assert "error" in H("gerente").ejecutar("borrar_todo", {})


def test_sin_motores_responde_con_aviso():
    r = uma.responder({"OLLAMA_URL": "http://127.0.0.1:9"}, H("admin"), "hola", [])
    assert r["motor"] is None and r["respuesta"]
