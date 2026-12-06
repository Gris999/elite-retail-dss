"""UMA · asistente de voz y chat de Elite Retail.

Es un AGENTE: un modelo de lenguaje ya entrenado (Gemini en internet u Ollama local) que entiende la pregunta,
decide qué herramienta usar y responde en español. Las herramientas leen el Data Warehouse y los 3 modelos que
entrenamos nosotros (analisis/ia_entrenar.py): pronóstico, riesgo de abandono y anomalías.

Seguridad: cada herramienta declara qué roles la pueden usar (el gerente las ve todas, como en el resto de la app);
el modelo solo recibe las herramientas del rol de la sesión, así no puede leer datos de otro rol.
"""

import json
import time
import urllib.request
import urllib.error

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
MAX_PASOS = 4  # rondas de herramientas por pregunta


def _gbp(v):
    v = float(v or 0)
    return f"£ {v / 1e6:,.1f} M".replace(",", "X").replace(".", ",").replace("X", ".") if abs(v) >= 1e6 else f"£ {v:,.0f}".replace(",", ".")


class Herramientas:
    """Cada método público es una herramienta. ROLES dice quién puede usarla."""

    ROLES = {
        "resumen_general": ("gerente",),
        "ventas_por_tienda": ("gerente", "encargado"),
        "pronostico_ventas": ("gerente", "encargado", "compras"),
        "clientes_en_riesgo": ("gerente",),
        "ventas_raras": ("gerente", "encargado"),
        "compras_y_proveedores": ("gerente", "compras"),
        "mis_ventas": ("vendedor",),
        "como_funciona_uma": ("vendedor", "encargado", "compras", "gerente", "admin"),
    }
    DESCRIPCION = {
        "resumen_general": "Ventas, margen y clientes del año 2025 y ventas frente a la meta de los últimos meses.",
        "ventas_por_tienda": "Ventas de 2025 por tienda (mejores y peores). El encargado solo ve su tienda.",
        "pronostico_ventas": "Pronóstico de ventas de enero a marzo de 2026 (modelo entrenado), total y por tienda.",
        "clientes_en_riesgo": "Clientes que podrían dejar de comprar (modelo EXPERIMENTAL: en datos de Elite acierta como el azar; para decidir usa los grupos RFM).",
        "ventas_raras": "Líneas de venta anómalas detectadas por el modelo Isolation Forest (posibles errores de caja o fraude).",
        "compras_y_proveedores": "Mejores proveedores y reparto óptimo del presupuesto de promoción por categoría (optimización).",
        "mis_ventas": "Ventas del vendedor de la sesión frente a su meta, mes a mes.",
        "como_funciona_uma": "Explica cómo funciona UMA y qué modelos de IA usa, con sus métricas.",
    }

    def __init__(self, u, Q, R, IA, ventas_vs_meta):
        self.u, self.Q, self.R, self.IA, self.vvm = u, Q, R, IA, ventas_vs_meta

    def disponibles(self):
        r = self.u["rol"]
        return [n for n, roles in self.ROLES.items() if r in roles]

    def ejecutar(self, nombre, args):
        if nombre not in self.disponibles():
            return {"error": "Esa información no está permitida para tu rol."}
        return getattr(self, nombre)(**(args or {}))

    # ---- herramientas ----
    def _tienda_propia(self):
        df = self.Q("SELECT store_name FROM dim_tienda WHERE store_id=%s", (self.u.get("store_id") or 1,))
        return df.store_name[0] if len(df) else None

    def resumen_general(self):
        k = self.R["kpis"]
        mes = self.Q("SELECT tiempo_key, SUM(sales_amount) ventas FROM fact_ventas GROUP BY tiempo_key ORDER BY tiempo_key")
        meta = self.Q("SELECT tiempo_key, SUM(meta_ventas) meta FROM fact_metas GROUP BY tiempo_key")
        m = mes.merge(meta, on="tiempo_key", how="left").tail(3)
        return dict(kpis=k, ultimos_meses=[dict(mes=int(r.tiempo_key), ventas=_gbp(r.ventas), meta=_gbp(r.meta),
                                                 cumplimiento_pct=round(100 * r.ventas / r.meta, 1) if r.meta else None) for r in m.itertuples()],
                    corte="31/12/2025")

    def ventas_por_tienda(self):
        df = self.Q("""SELECT t.store_name tienda, SUM(f.sales_amount) ventas, SUM(f.gross_margin) margen FROM fact_ventas f
                       JOIN dim_tienda t ON t.tienda_key=f.tienda_key GROUP BY t.store_name ORDER BY ventas DESC""")
        if self.u["rol"] == "encargado":
            df = df[df.tienda == self._tienda_propia()]
        return [dict(tienda=r.tienda, ventas=_gbp(r.ventas), margen=_gbp(r.margen), puesto=i + 1) for i, r in enumerate(df.itertuples())]

    def pronostico_ventas(self):
        p = self.IA["pronostico"]
        tiendas = p["tiendas"]
        if self.u["rol"] == "encargado":
            tiendas = [t for t in tiendas if t["tienda"] == self._tienda_propia()]
        else:
            tiendas = tiendas[:3] + tiendas[-3:]
        return dict(metodo=p["metodo"], meses=p["meses"], error_del_modelo_pct=p["error_modelo_pct"],
                    error_metodo_ingenuo_pct=p["error_ingenuo_pct"],
                    total_con_temporada_real=[_gbp(v) for v in p["total"]["con_patron_real"]],
                    total_si_sigue_igual=[_gbp(v) for v in p["total"]["sin_patron"]],
                    tiendas=[dict(tienda=t["tienda"], con_temporada=[_gbp(v) for v in t["con_patron_real"]]) for t in tiendas],
                    nota="El dataset oficial no tiene temporadas; 'con temporada' aplica el patrón de un minorista real del Reino Unido.")

    def clientes_en_riesgo(self, cuantos=5):
        r = self.IA["riesgo"]
        return dict(advertencia=("EXPERIMENTAL: entrenado con otra tienda real (UCI); sobre los clientes de Elite su AUC es "
                                 f"{r.get('auc_aplicado_a_elite', 0.5)}, igual que el azar. No usarlo como prueba; para decidir, usar los grupos RFM "
                                 "(«En riesgo (eran buenos)»). Díselo al usuario."),
                    modelo=r["modelo"], en_riesgo_alto=r["en_riesgo_alto"], de_un_total=r["clientes_evaluados"],
                    dinero_que_compraban=_gbp(r["monto_en_riesgo"]), por_nivel=r["por_nivel"],
                    ejemplos=r["top"][: max(1, min(int(cuantos), 10))])

    def ventas_raras(self):
        a = self.IA["anomalias"]
        top = a["top"]
        por = a["por_tienda"]
        if self.u["rol"] == "encargado":
            t = self._tienda_propia()
            top, por = [x for x in top if x["tienda"] == t], {t: por.get(t, 0)}
        return dict(modelo=a["modelo"], lineas_revisadas=a["lineas_revisadas"], raras=a["anomalas"], importe=_gbp(a["importe_anomalo"]),
                    tiendas_con_mas=dict(list(por.items())[:3]), ejemplos=top[:5])

    def compras_y_proveedores(self):
        o = self.R["optimizacion"]
        prov = self.Q("""SELECT TOP 5 pr.company_name proveedor, SUM(sales_amount) ventas, SUM(gross_margin) margen FROM fact_ventas f
                         JOIN dim_proveedor pr ON pr.proveedor_key=f.proveedor_key GROUP BY pr.company_name ORDER BY margen DESC""")
        return dict(mejores_proveedores=[dict(proveedor=r.proveedor, ventas=_gbp(r.ventas), margen=_gbp(r.margen)) for r in prov.itertuples()],
                    optimizacion=dict(presupuesto=_gbp(o["presupuesto"]), supuesto=o["supuesto"], margen_optimo=_gbp(o["margen_neto_optimo"]),
                                      margen_si_se_reparte_igual=_gbp(o["margen_neto_uniforme"]), reparto=o["reparto"]),
                    pronostico_total_proximos_meses=[_gbp(v) for v in self.IA["pronostico"]["total"]["con_patron_real"]])

    def mis_ventas(self):
        m = self.vvm(self.u.get("staff_id") or 210).tail(4)
        return [dict(mes=int(r.tiempo_key), ventas=_gbp(r.ventas), meta=_gbp(r.meta),
                     cumplimiento_pct=round(100 * r.ventas / r.meta, 1) if r.meta else None) for r in m.itertuples()]

    def como_funciona_uma(self):
        IA = self.IA
        return dict(cerebro="modelo de lenguaje ya entrenado (Gemini u Ollama local) que decide qué herramienta usar",
                    modelos_entrenados_por_el_equipo=[
                        dict(nombre="pronóstico", detalle=IA["pronostico"]["metodo"], error_pct=IA["pronostico"]["error_modelo_pct"]),
                        dict(nombre="riesgo de abandono", detalle=IA["riesgo"]["entrenado_con"], auc=IA["riesgo"]["auc_uci"],
                             auc_si_se_entrena_con_elite=IA["riesgo"]["auc_solo_elite"]),
                        dict(nombre="ventas raras", detalle=IA["anomalias"]["modelo"])],
                    por_que_datos_externos="el dataset oficial es sintético: entrenado solo con él, el modelo acierta como una moneda (AUC ≈ 0,5)")


def _sistema(u):
    return (f"Eres UMA, la asistente de Elite Retail UK (cadena de 20 tiendas). Hablas con {u['nombre']} (rol: {u['rol']}). "
            "Responde SIEMPRE en español, en 2 a 4 frases cortas y claras, como si hablaras en voz alta: sin tablas, sin markdown, "
            "sin listas largas. Para cualquier dato usa las herramientas; nunca inventes cifras. Redondea y usa £ con millones (M). "
            "Si algo no está en tus herramientas o no está permitido para el rol, dilo con amabilidad. Los datos llegan al 31/12/2025. "
            "Cuando sirva, termina con una recomendación concreta.")


def _post(url, cuerpo, cabeceras, timeout):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), headers={"Content-Type": "application/json", **cabeceras})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - URL fija de configuración
        return json.loads(r.read())


def _gemini(env, h, pregunta, historial):
    clave = env.get("GEMINI_API_KEY")
    if not clave:
        raise RuntimeError("sin GEMINI_API_KEY")
    decl = [dict(name=n, description=h.DESCRIPCION[n],
                 **({"parameters": {"type": "OBJECT", "properties": {"cuantos": {"type": "INTEGER"}}}} if n == "clientes_en_riesgo" else {}))
            for n in h.disponibles()]
    cont = [dict(role="user" if m["de"] == "yo" else "model", parts=[{"text": m["texto"]}]) for m in historial]
    cont.append(dict(role="user", parts=[{"text": pregunta}]))
    usadas = []
    for _ in range(MAX_PASOS + 1):
        r = _post(GEMINI_URL.format(m=env.get("GEMINI_MODELO", "gemini-3.5-flash-lite")),
                  dict(system_instruction={"parts": [{"text": _sistema(h.u)}]}, contents=cont, tools=[{"functionDeclarations": decl}],
                       generationConfig={"temperature": 0.3}),
                  {"x-goog-api-key": clave}, 25)
        partes = r["candidates"][0]["content"].get("parts", [])
        llamadas = [p["functionCall"] for p in partes if "functionCall" in p]
        if not llamadas:
            return "".join(p.get("text", "") for p in partes).strip(), usadas
        cont.append(dict(role="model", parts=partes))
        res = []
        for f in llamadas:
            usadas.append(f["name"])
            res.append({"functionResponse": {"name": f["name"], "response": {"resultado": h.ejecutar(f["name"], f.get("args"))}}})
        cont.append(dict(role="user", parts=res))
    raise RuntimeError("demasiadas herramientas")


def _ollama(env, h, pregunta, historial):
    tools = [dict(type="function", function=dict(name=n, description=h.DESCRIPCION[n],
                                                  parameters={"type": "object", "properties": {"cuantos": {"type": "integer"}} if n == "clientes_en_riesgo" else {}}))
             for n in h.disponibles()]
    msgs = [dict(role="system", content=_sistema(h.u))]
    msgs += [dict(role="user" if m["de"] == "yo" else "assistant", content=m["texto"]) for m in historial]
    msgs.append(dict(role="user", content=pregunta))
    usadas = []
    url = env.get("OLLAMA_URL", "http://localhost:11434").rstrip("/") + "/api/chat"
    for _ in range(MAX_PASOS + 1):
        r = _post(url, dict(model=env.get("OLLAMA_MODELO", "qwen3:4b-instruct-2507-q4_K_M"), messages=msgs, tools=tools, stream=False,
                            options={"temperature": 0.3}, keep_alive="30m"), {}, 120)
        m = r["message"]
        if not m.get("tool_calls"):
            return m.get("content", "").strip(), usadas
        msgs.append(m)
        for t in m["tool_calls"]:
            f = t["function"]
            usadas.append(f["name"])
            msgs.append(dict(role="tool", tool_name=f["name"], content=json.dumps(h.ejecutar(f["name"], f.get("arguments")), ensure_ascii=False, default=str)))
    raise RuntimeError("demasiadas herramientas")


def responder(env, h, pregunta, historial, motor="auto"):
    """Prueba Gemini (rápido, en internet) y, si no hay clave o falla, Ollama (local, sin internet)."""
    orden = {"gemini": [_gemini], "ollama": [_ollama]}.get(motor, [_gemini, _ollama])
    fallos = []
    for f in orden:
        t0 = time.monotonic()
        try:
            texto, usadas = f(env, h, pregunta, historial)
            return dict(respuesta=texto or "No encontré una respuesta. ¿Puedes preguntarlo de otra forma?",
                        motor=f.__name__[1:], herramientas=usadas, segundos=round(time.monotonic() - t0, 1))
        except (urllib.error.URLError, RuntimeError, KeyError, IndexError, TimeoutError, ValueError) as e:
            fallos.append(f"{f.__name__[1:]}: {type(e).__name__}")
    return dict(respuesta="Ahora no puedo pensar: no hay conexión con Gemini ni con Ollama.", motor=None, herramientas=[], fallos=fallos)
