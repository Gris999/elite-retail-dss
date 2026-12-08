"""UMA: cada rol solo recibe sus herramientas (no puede leer datos de otro rol) y responde aunque no haya motores."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import uma  # noqa: E402


def H(rol):
    return uma.Herramientas(dict(usuario="t", rol=rol, nombre="Prueba", store_id=1, staff_id=210), None, {}, {})


def test_compras_no_ve_datos_de_gerencia():
    h = H("compras")
    assert "clientes_en_riesgo" not in h.disponibles() and "compras_y_proveedores" in h.disponibles()
    assert "error" in h.ejecutar("clientes_en_riesgo", {})


def test_gerente_ve_todas():
    # sin herencia: el gerente ve todo lo suyo
    assert set(H("gerente").disponibles()) == {n for n, r in uma.Herramientas.ROLES.items() if "gerente" in r}
    assert "como_funciona_uma" in H("admin").disponibles() and "resumen_general" not in H("admin").disponibles()


def test_herramienta_inexistente():
    assert "error" in H("gerente").ejecutar("borrar_todo", {})


def test_sin_motores_responde_con_aviso():
    r = uma.responder({"OLLAMA_URL": "http://127.0.0.1:9"}, H("admin"), "hola", [])
    assert r["motor"] is None and r["respuesta"]
