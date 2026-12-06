"""Elite Retail · Sistema de Soporte a Decisiones por rol (Flask + SQL Server).
Roles y nivel de decisión: vendedor (operativo) · encargado de mercado (operativo/táctico) · compras (táctico) · gerente (estratégico) · admin (técnico).
Ejecutar:  .venv/bin/python app/servidor.py   ->  http://localhost:8800
"""

import os
import sys
import json
import subprocess
import functools
import decimal
import logging
import secrets
import time
import datetime as dt
import pandas as pd
import pymssql
import warnings
from flask import Flask, jsonify, request, session, send_from_directory
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uma
from seguridad import EntradaInvalida, LimiteIntentos, CABECERAS, cargar_config, validar_conteo, validar_devolucion, validar_busqueda
from seguridad import KPIS_DECISION, ESTADOS_DECISION, validar_decision, validar_estado, validar_medicion

warnings.filterwarnings("ignore", category=UserWarning)  # aviso de pandas por usar DBAPI sin SQLAlchemy
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("elite")
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
env = cargar_config(f"{B}/.env")
app = Flask(__name__, static_folder="static")
app.config.update(
    SECRET_KEY=env["APP_SECRET"],
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=env.get("APP_HTTPS") == "1",
    PERMANENT_SESSION_LIFETIME=dt.timedelta(hours=8),
    MAX_CONTENT_LENGTH=16 * 1024,
)
INTENTOS = LimiteIntentos()
if env.get("APP_HTTPS") == "1":  # detrás del proxy HTTPS (Caddy): confiar en X-Forwarded-Proto de un solo salto
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
MES_ACTUAL, CORTE = 202512, "31/12/2025"  # último mes del dataset oficial (2025)


def db(name="DW_Elite_Retail_Destino"):
    """Conexión con el usuario de mínimo privilegio app_elite (la app nunca usa sa; ver datos/preparar_base.py)."""
    usuario, clave = env["MSSQL_APP_USER"], env["MSSQL_APP_PASSWORD"]
    return pymssql.connect(
        server=env["MSSQL_HOST"],
        port=env["MSSQL_PORT"],
        user=usuario,
        password=clave,
        database=name,
        autocommit=True,
        login_timeout=10,
        timeout=60,
    )


CACHE, CACHE_TTL = {}, 600  # lecturas del DW: solo cambian con la carga del ETL


def Q(sql, params=None, name="DW_Elite_Retail_Destino"):
    """Consulta parametrizada. Las del DW (salvo bitácora/catálogo) se guardan 10 min; el TPS siempre se lee en vivo."""
    cacheable = name == "DW_Elite_Retail_Destino" and "etl_" not in sql and "sys." not in sql
    clave = (sql, tuple(params or ()))
    if cacheable and clave in CACHE and time.monotonic() - CACHE[clave][0] < CACHE_TTL:
        return CACHE[clave][1].copy()
    df = _leer(sql, params, name)
    if cacheable:
        CACHE[clave] = (time.monotonic(), df)
    return df.copy()


def _leer(sql, params, name):
    c = db(name)
    try:
        df = pd.read_sql(sql, c, params=params)
    finally:
        c.close()
    for col in df.columns:
        if df[col].map(lambda x: isinstance(x, decimal.Decimal)).any():
            df[col] = df[col].astype(float)
    return df


def recs(df):
    return json.loads(df.to_json(orient="records", date_format="iso"))


def rol(*permitidos):
    def deco(f):
        @functools.wraps(f)
        def w(*a, **k):
            u = session.get("u")
            if not u:
                return jsonify(codigo=401, error="No autenticado"), 401
            if u["rol"] not in permitidos:  # sin herencia: cada rol solo lo suyo (RF-04)
                return jsonify(codigo=403, error="Sin permiso para este rol"), 403
            return f(u, *a, **k)

        return w

    return deco


# ---------------- errores uniformes y cabeceras de seguridad ----------------
@app.errorhandler(EntradaInvalida)
def _invalida(e):
    return jsonify(codigo=400, error=str(e)), 400


@app.errorhandler(HTTPException)
def _http(e):
    return jsonify(codigo=e.code, error=e.description), e.code


@app.errorhandler(Exception)
def _error(e):
    log.exception("Error no controlado en %s", request.path)
    return jsonify(codigo=500, error="Error interno. Intente de nuevo o avise al administrador."), 500


@app.before_request
def _csrf():
    """Protección CSRF (OWASP A01): toda escritura exige el token de la sesión en la cabecera X-CSRF-Token."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.path.startswith("/api/") and not request.path.endswith("/login"):
        token = session.get("csrf")
        if not token or not secrets.compare_digest(token, request.headers.get("X-CSRF-Token", "")):
            return jsonify(codigo=403, error="Solicitud no válida (token CSRF). Vuelva a iniciar sesión."), 403
    return None


@app.after_request
def _cabeceras(r):
    r.headers.update(CABECERAS)
    if env.get("APP_HTTPS") == "1":
        r.headers["Strict-Transport-Security"] = "max-age=31536000"
    return r


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/salud")
def salud():
    try:
        Q("SELECT 1 ok")
        return jsonify(estado="ok")
    except Exception:
        log.exception("health check")
        return jsonify(estado="sin base de datos"), 503


@app.post("/api/login")
def login():
    d = request.get_json(silent=True) or {}
    usuario = str(d.get("usuario", ""))[:40]
    ip = request.remote_addr
    if INTENTOS.bloqueado(ip):
        return jsonify(codigo=429, error="Demasiados intentos. Espere 5 minutos."), 429
    r = Q("SELECT * FROM usuarios WHERE usuario=%s", (usuario,), "TPS_Elite_Retail")
    if r.empty or not check_password_hash(r.clave_hash[0], str(d.get("clave", ""))):
        INTENTOS.fallo(ip)
        log.warning("login fallido usuario=%s ip=%s", usuario, ip)
        return jsonify(codigo=401, error="Usuario o contraseña incorrectos"), 401
    INTENTOS.exito(ip)
    session.clear()
    session.permanent = True
    x = r.iloc[0]
    session["u"] = dict(
        usuario=x.usuario,
        rol=x.rol,
        nombre=x.nombre,
        store_id=None if pd.isna(x.store_id) else int(x.store_id),
        staff_id=None if pd.isna(x.staff_id) else int(x.staff_id),
    )
    session["csrf"] = secrets.token_urlsafe(32)
    return jsonify(dict(session["u"], csrf=session["csrf"]))


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/yo")
def yo():
    if not session.get("u"):
        return jsonify(codigo=401, error="No autenticado"), 401
    try:  # para que cada pantalla diga de cuándo son los datos (UX: visibilidad del estado)
        r = Q("SELECT TOP 1 CONVERT(varchar(16),fin,120) fin FROM etl_bitacora WHERE fin IS NOT NULL ORDER BY carga_id DESC")
        act = str(r.iloc[0]["fin"]) if len(r) else None
    except Exception:
        act = None
    return jsonify(dict(session["u"], csrf=session.get("csrf", ""), actualizado=act))


# ---------------- VENDEDOR (operativo) ----------------
def _ventas_vs_meta(sf):
    """Ventas mensuales del vendedor y su meta (meta de la tienda repartida entre su equipo)."""
    mes = Q(
        """SELECT tiempo_key, SUM(sales_amount) ventas, COUNT(DISTINCT sale_id) facturas, COUNT(DISTINCT cliente_key) clientes FROM fact_ventas f
               JOIN dim_empleado e ON e.empleado_key=f.empleado_key WHERE e.staff_id=%s GROUP BY tiempo_key ORDER BY tiempo_key""",
        (sf,),
    )
    n_eq = Q(
        "SELECT COUNT(*) n FROM TPS_Elite_Retail.dbo.staff_records WHERE store_id=(SELECT store_id FROM TPS_Elite_Retail.dbo.staff_records WHERE staff_id=%s)",
        (sf,),
    ).n[0]
    meta = Q(
        """SELECT m.tiempo_key, m.meta_ventas/%s meta FROM fact_metas m JOIN dim_tienda t ON t.tienda_key=m.tienda_key
                WHERE t.store_id=(SELECT store_id FROM TPS_Elite_Retail.dbo.staff_records WHERE staff_id=%s)""",
        (int(n_eq), sf),
    )
    mes = mes.merge(meta, on="tiempo_key", how="left")
    return mes


@app.get("/api/vendedor")
@rol("vendedor")
def vendedor(u):
    sf = u["staff_id"] or 210
    mes = _ventas_vs_meta(sf)
    cli = Q(
        """SELECT TOP 300 c.customer_id, c.country, c.loyalty_tier_name nivel, MAX(f.fecha_venta) ultima, COUNT(DISTINCT f.sale_id) compras, SUM(f.sales_amount) total
               FROM fact_ventas f JOIN dim_empleado e ON e.empleado_key=f.empleado_key JOIN dim_cliente c ON c.cliente_key=f.cliente_key
               WHERE e.staff_id=%s AND c.customer_id<>0 GROUP BY c.customer_id, c.country, c.loyalty_tier_name ORDER BY total DESC""",
        (sf,),
    )
    cli["dias_sin_comprar"] = (pd.Timestamp("2025-12-31") - pd.to_datetime(cli.ultima)).dt.days
    llamar = cli[cli.dias_sin_comprar > 60].sort_values("total", ascending=False).head(12)
    prod = Q(
        """SELECT TOP 10 p.sku_code, p.product_name, SUM(quantity) unidades, SUM(sales_amount) ventas FROM fact_ventas f JOIN dim_empleado e ON e.empleado_key=f.empleado_key
                JOIN dim_producto p ON p.producto_key=f.producto_key WHERE e.staff_id=%s AND f.tiempo_key>=202510 GROUP BY p.sku_code, p.product_name ORDER BY ventas DESC""",
        (sf,),
    )
    act = mes[mes.tiempo_key == MES_ACTUAL].iloc[0] if (mes.tiempo_key == MES_ACTUAL).any() else None
    return jsonify(
        mes=recs(mes),
        clientes_top=recs(cli.head(10)),
        llamar=recs(llamar),
        productos=recs(prod),
        corte=CORTE,
        actual=dict(ventas=float(act.ventas), meta=float(act.meta), facturas=int(act.facturas), clientes=int(act.clientes))
        if act is not None
        else None,
    )


# ---------------- ENCARGADO DE MERCADO (operativo / táctico) ----------------
def _registros_tienda(st):
    """Últimos conteos y devoluciones que el encargado registró en la app (TPS)."""
    conteos = Q(
        """SELECT TOP 15 i.conteo_id, i.fecha, p.sku_code, p.product_name, i.stock_sistema, i.stock_contado, i.stock_contado-i.stock_sistema diferencia, i.registrado_por
                   FROM inventario_conteos i JOIN products_catalog p ON p.product_id=i.product_id WHERE i.store_id=%s ORDER BY i.conteo_id DESC""",
        (st,),
        "TPS_Elite_Retail",
    )
    devreg = Q(
        """SELECT TOP 15 d.devolucion_id, d.fecha, p.sku_code, p.product_name, d.quantity, d.motivo, d.registrado_por FROM devoluciones_registradas d
                  JOIN products_catalog p ON p.product_id=d.product_id WHERE d.store_id=%s ORDER BY d.devolucion_id DESC""",
        (st,),
        "TPS_Elite_Retail",
    )
    return conteos, devreg


@app.get("/api/encargado")
@rol("encargado")
def encargado(u):
    st = u["store_id"] or 1
    mes = (
        Q(
            """SELECT f.tiempo_key, SUM(sales_amount) ventas, SUM(gross_margin) margen FROM fact_ventas f JOIN dim_tienda t ON t.tienda_key=f.tienda_key
               WHERE t.store_id=%s GROUP BY f.tiempo_key""",
            (st,),
        )
        .merge(
            Q(
                "SELECT m.tiempo_key, meta_ventas meta FROM fact_metas m JOIN dim_tienda t ON t.tienda_key=m.tienda_key WHERE t.store_id=%s",
                (st,),
            ),
            on="tiempo_key",
            how="left",
        )
        .sort_values("tiempo_key")
    )
    dev = Q(
        """SELECT TOP 8 p.sku_code, p.product_name, SUM(d.quantity) unidades, SUM(d.importe) importe FROM fact_devoluciones d JOIN dim_tienda t ON t.tienda_key=d.tienda_key
               JOIN dim_producto p ON p.producto_key=d.producto_key WHERE t.store_id=%s AND d.tiempo_key>=202507 GROUP BY p.sku_code, p.product_name ORDER BY importe DESC""",
        (st,),
    )
    rot = Q(
        """SELECT TOP 10 p.sku_code, p.product_name, SUM(quantity) unidades_90d, SUM(quantity)/13.0 por_semana FROM fact_ventas f JOIN dim_tienda t ON t.tienda_key=f.tienda_key
               JOIN dim_producto p ON p.producto_key=f.producto_key WHERE t.store_id=%s AND f.fecha_venta>='2025-10-01' GROUP BY p.sku_code, p.product_name ORDER BY unidades_90d DESC""",
        (st,),
    )
    conteos, devreg = _registros_tienda(st)
    exact = None if conteos.empty else round(100 * (conteos.diferencia == 0).mean(), 1)
    nombre = Q("SELECT store_name FROM dim_tienda WHERE store_id=%s", (st,)).store_name[0]
    return jsonify(
        mercado=nombre,
        mes=recs(mes),
        devoluciones=recs(dev),
        rotacion=recs(rot),
        conteos=recs(conteos),
        devoluciones_registradas=recs(devreg),
        exactitud=exact,
        corte=CORTE,
    )


@app.get("/api/producto")
@rol("encargado", "vendedor", "compras")
def buscar_producto(u):
    q = validar_busqueda(request.args.get("q"))
    return jsonify(
        recs(
            Q(
                "SELECT TOP 8 product_id, sku_code, product_name FROM products_catalog WHERE sku_code LIKE %s OR product_name LIKE %s ORDER BY sku_code",
                (q + "%", "%" + q + "%"),
                "TPS_Elite_Retail",
            )
        )
    )


def _producto_existe(pid):
    if Q("SELECT COUNT(*) n FROM products_catalog WHERE product_id=%s", (pid,), "TPS_Elite_Retail").n[0] == 0:
        raise EntradaInvalida("El producto no existe")


def _insertar(sql, vals):
    c = db("TPS_Elite_Retail")
    try:
        c.cursor().execute(sql, vals)
    finally:
        c.close()


@app.post("/api/conteo")
@rol("encargado")
def conteo(u):
    pid, s, k = validar_conteo(request.get_json(silent=True))
    _producto_existe(pid)
    _insertar(
        "INSERT INTO inventario_conteos(fecha, store_id, product_id, stock_sistema, stock_contado, registrado_por) VALUES(CAST(GETDATE() AS DATE),%s,%s,%s,%s,%s)",
        (u["store_id"] or 1, pid, s, k, u["usuario"]),
    )
    return jsonify(ok=True, mensaje="Conteo registrado. Entrará al DW en la próxima carga del ETL.")


@app.post("/api/devolucion")
@rol("encargado")
def devolucion(u):
    pid, q, motivo = validar_devolucion(request.get_json(silent=True))
    _producto_existe(pid)
    _insertar(
        "INSERT INTO devoluciones_registradas(fecha, store_id, product_id, quantity, motivo, registrado_por) VALUES(CAST(GETDATE() AS DATE),%s,%s,%s,%s,%s)",
        (u["store_id"] or 1, pid, q, motivo, u["usuario"]),
    )
    return jsonify(ok=True, mensaje="Devolución registrada. Entrará al DW en la próxima carga del ETL.")


# ---------------- COMPRAS (táctico) ----------------
@app.get("/api/compras")
@rol("compras")
def compras(u):
    R = json.load(open(f"{B}/analisis/resultados.json"))
    prov = Q("""SELECT pr.company_name proveedor, SUM(sales_amount) ventas, SUM(cost_amount) costo, SUM(gross_margin) margen, COUNT(DISTINCT producto_key) productos
                FROM fact_ventas f JOIN dim_proveedor pr ON pr.proveedor_key=f.proveedor_key GROUP BY pr.company_name ORDER BY ventas DESC""")
    cat = Q("""SELECT p.category_name categoria, SUM(sales_amount) ventas, SUM(gross_margin) margen, SUM(quantity) unidades FROM fact_ventas f JOIN dim_producto p ON p.producto_key=f.producto_key
               GROUP BY p.category_name ORDER BY ventas DESC""")
    tend = Q("""SELECT TOP 10 p.sku_code, p.product_name,
                SUM(CASE WHEN f.fecha_venta>='2025-10-01' THEN quantity ELSE 0 END) ult_90, SUM(CASE WHEN f.fecha_venta>='2025-07-01' AND f.fecha_venta<'2025-10-01' THEN quantity ELSE 0 END) prev_90
                FROM fact_ventas f JOIN dim_producto p ON p.producto_key=f.producto_key WHERE f.fecha_venta>='2025-07-01' GROUP BY p.sku_code, p.product_name
                HAVING SUM(CASE WHEN f.fecha_venta>='2025-07-01' AND f.fecha_venta<'2025-10-01' THEN quantity ELSE 0 END) > 100
                    ORDER BY 1.0*SUM(CASE WHEN f.fecha_venta>='2025-10-01' THEN quantity ELSE 0 END)
                    / SUM(CASE WHEN f.fecha_venta>='2025-07-01' AND f.fecha_venta<'2025-10-01' THEN quantity ELSE 0 END) DESC""")
    return jsonify(
        proveedores=recs(prov),
        categorias=recs(cat),
        tendencia=recs(tend),
        regresion_precio=R["regresion_precio"],
        pareto=R["pareto_productos"],
        inactivos=R["inactivos"],
        margen_rango=R["margen_rango_productos"],
        proveedores_resumen=R["proveedores"],
        escenario=R["escenario_costo_10"],
        optimizacion=R["optimizacion"],
        corte=CORTE,
    )


# ---------------- GERENTE (estratégico) ----------------
@app.get("/api/gerente")
@rol("gerente")
def gerente(u):
    R = json.load(open(f"{B}/analisis/resultados.json"))
    mes = Q(
        "SELECT tiempo_key, SUM(sales_amount) ventas, SUM(gross_margin) margen FROM fact_ventas GROUP BY tiempo_key ORDER BY tiempo_key"
    )
    meta = Q("SELECT tiempo_key, SUM(meta_ventas) meta FROM fact_metas GROUP BY tiempo_key")
    mer = Q("""SELECT t.store_name mercado, SUM(sales_amount) ventas, COUNT(DISTINCT sale_id) facturas, COUNT(DISTINCT
        cliente_key) clientes, MAX(t.square_footage) m2, SUM(sales_amount)/MAX(t.square_footage) por_m2 FROM fact_ventas f
               JOIN dim_tienda t ON t.tienda_key=f.tienda_key GROUP BY t.store_name ORDER BY ventas DESC""")
    return jsonify(r=R, mes=recs(mes.merge(meta, on="tiempo_key", how="left")), mercados=recs(mer), corte=CORTE)


# ---------------- DECISIONES (cerrar el ciclo: analizar → decidir → ejecutar → medir) ----------------
def _valor_kpi(kpi):
    """Valor del indicador en el último mes cargado en el DW: cuando el ETL trae datos nuevos, el avance se mueve solo."""
    r = Q("""SELECT SUM(sales_amount) ventas, SUM(gross_margin) margen, COUNT(DISTINCT sale_id) facturas FROM fact_ventas
             WHERE tiempo_key=(SELECT MAX(tiempo_key) FROM fact_ventas)""").iloc[0]
    ventas = float(r.ventas or 0)
    if kpi == "ventas_mes":
        return ventas
    if kpi == "margen_pct":
        return round(100 * float(r.margen or 0) / ventas, 2) if ventas else 0.0
    return round(ventas / float(r.facturas), 2) if r.facturas else 0.0  # ticket promedio


TRANSICIONES = {"Aprobada": ("En curso", "Descartada"), "En curso": ("Hecha", "Descartada"), "Hecha": (), "Descartada": ()}


def _avance(inicial, meta, actual):
    """Avance real (puede ser <0 si empeora o >100 si se supera) y avance acotado solo para dibujar la barra.
    Sirve para indicadores que deben subir (meta > inicial) o bajar (meta < inicial)."""
    real = 100 * (actual - inicial) / (meta - inicial)
    return round(real, 1), round(max(0.0, min(100.0, real)), 1)


@app.get("/api/decisiones")
@rol("gerente")
def decisiones(u):
    d = Q("""SELECT decision_id, CONVERT(varchar(10),fecha,23) fecha, alternativa, estado, responsable, CONVERT(varchar(10),fecha_limite,23) fecha_limite,
             kpi, valor_inicial, meta, nota, decidido_por FROM decisiones ORDER BY decision_id DESC""", None, "TPS_Elite_Retail")
    med = Q("""SELECT m.decision_id, m.valor, CONVERT(varchar(16),m.fecha,120) fecha, m.origen FROM decision_mediciones m
               JOIN (SELECT decision_id, MAX(medicion_id) mx FROM decision_mediciones GROUP BY decision_id) u ON u.mx=m.medicion_id""", None, "TPS_Elite_Retail")
    ultima = {int(r.decision_id): r for r in med.itertuples()}
    actual = {k: _valor_kpi(k) for k in KPIS_DECISION}
    hoy = time.strftime("%Y-%m-%d")
    filas = recs(d)
    for f in filas:
        m = ultima.get(f["decision_id"])
        f["valor_actual"] = float(m.valor) if m else actual[f["kpi"]]
        f["medido"] = m.fecha if m else None
        f["kpi_nombre"] = KPIS_DECISION[f["kpi"]]
        f["avance_real"], f["avance_pct"] = _avance(f["valor_inicial"], f["meta"], f["valor_actual"])
        f["vencida"] = bool(f["fecha_limite"] and f["estado"] in ("Aprobada", "En curso") and f["fecha_limite"] < hoy)
        f["siguientes"] = list(TRANSICIONES[f["estado"]])
    return jsonify(decisiones=filas, kpis=[{"id": k, "nombre": v, "actual": actual[k]} for k, v in KPIS_DECISION.items()],
                   estados=ESTADOS_DECISION, aviso_datos="Los datos son del año 2025 (dataset fijo): el avance automático no cambia; registra mediciones para ver la evolución.")


@app.get("/api/decisiones/<int:did>/historial")
@rol("gerente")
def historial_decision(u, did):
    ev = Q("""SELECT CONVERT(varchar(16),fecha,120) fecha, estado_antes, estado_nuevo, comentario, usuario FROM decision_eventos
              WHERE decision_id=%s ORDER BY evento_id""", (did,), "TPS_Elite_Retail")
    me = Q("""SELECT CONVERT(varchar(16),fecha,120) fecha, valor, origen, nota, usuario FROM decision_mediciones
              WHERE decision_id=%s ORDER BY medicion_id""", (did,), "TPS_Elite_Retail")
    return jsonify(eventos=recs(ev), mediciones=recs(me))


def _decision(did):
    d = Q("SELECT estado, kpi FROM decisiones WHERE decision_id=%s", (did,), "TPS_Elite_Retail")
    if d.empty:
        return None
    return d.iloc[0]


@app.post("/api/decisiones")
@rol("gerente")
def nueva_decision(u):
    alt, resp, limite, kpi, meta, nota = validar_decision(request.get_json(silent=True))
    inicial = _valor_kpi(kpi)
    if abs(meta - inicial) < 1e-9:
        raise EntradaInvalida("La meta debe ser distinta del valor actual")
    c = db("TPS_Elite_Retail")
    try:
        cur = c.cursor()
        cur.execute(
            "INSERT INTO decisiones(alternativa, responsable, fecha_limite, kpi, valor_inicial, meta, nota, decidido_por) OUTPUT INSERTED.decision_id VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
            (alt, resp, limite, kpi, inicial, meta, nota, u["usuario"]),
        )
        did = cur.fetchone()[0]
        cur.execute("INSERT INTO decision_eventos(decision_id, estado_antes, estado_nuevo, comentario, usuario) VALUES(%s,NULL,'Aprobada',%s,%s)", (did, nota, u["usuario"]))
        cur.execute("INSERT INTO decision_mediciones(decision_id, valor, origen, nota, usuario) VALUES(%s,%s,'automatica','Valor inicial',%s)", (did, inicial, u["usuario"]))
    finally:
        c.close()
    log.info("decision %s nueva por %s: %s", did, u["usuario"], alt[:60])
    return jsonify(ok=True, id=int(did), mensaje="Decisión aprobada. Ya está en seguimiento.")


@app.post("/api/decisiones/<int:did>/estado")
@rol("gerente")
def estado_decision(u, did):
    e, comentario = validar_estado(request.get_json(silent=True))
    d = _decision(did)
    if d is None:
        return jsonify(codigo=404, error="La decisión no existe"), 404
    if e not in TRANSICIONES[d.estado]:
        raise EntradaInvalida(f"No se puede pasar de «{d.estado}» a «{e}»")
    _insertar("UPDATE decisiones SET estado=%s, actualizado=SYSDATETIME() WHERE decision_id=%s", (e, did))
    _insertar("INSERT INTO decision_eventos(decision_id, estado_antes, estado_nuevo, comentario, usuario) VALUES(%s,%s,%s,%s,%s)", (did, d.estado, e, comentario, u["usuario"]))
    log.info("decision %s: %s → %s por %s", did, d.estado, e, u["usuario"])
    return jsonify(ok=True)


@app.post("/api/decisiones/<int:did>/medicion")
@rol("gerente")
def medir_decision(u, did):
    valor, nota = validar_medicion(request.get_json(silent=True))
    if _decision(did) is None:
        return jsonify(codigo=404, error="La decisión no existe"), 404
    _insertar("INSERT INTO decision_mediciones(decision_id, valor, origen, nota, usuario) VALUES(%s,%s,'manual',%s,%s)", (did, valor, nota, u["usuario"]))
    log.info("decision %s: medicion %s por %s", did, valor, u["usuario"])
    return jsonify(ok=True, mensaje="Medición guardada")


# ---------------- ADMIN (técnico · ISO 22301) ----------------
@app.get("/api/admin")
@rol("admin")
def admin(u):
    bit = Q(
        "SELECT TOP 20 carga_id, CONVERT(varchar(19),inicio,120) inicio, DATEDIFF(SECOND,inicio,fin) segundos, estado, "
        "filas_leidas, filas_cargadas, filas_rechazadas, mensaje FROM etl_bitacora ORDER BY carga_id DESC"
    )
    rech = Q("SELECT motivo, accion, COUNT(*) filas FROM etl_rechazos GROUP BY motivo, accion ORDER BY filas DESC")
    tam = Q(
        """SELECT t.name tabla, SUM(p.rows) filas FROM sys.tables t JOIN sys.partitions p ON p.object_id=t.object_id AND p.index_id IN (0,1) GROUP BY t.name ORDER BY t.name"""
    )
    us = Q("SELECT usuario, rol, nombre FROM usuarios", None, "TPS_Elite_Retail")
    pend = Q(
        """SELECT (SELECT COUNT(*) FROM inventario_conteos WHERE conteo_id NOT IN (SELECT conteo_id FROM DW_Elite_Retail_Destino.dbo.fact_inventario)) conteos,
                       (SELECT COUNT(*) FROM devoluciones_registradas d WHERE NOT EXISTS (SELECT 1 FROM
                           DW_Elite_Retail_Destino.dbo.fact_devoluciones f WHERE f.origen='app_tienda' AND f.origen_id=d.devolucion_id)) devoluciones""",
        None,
        "TPS_Elite_Retail",
    )
    return jsonify(bitacora=recs(bit), rechazos=recs(rech), tablas=recs(tam), usuarios=recs(us), pendientes=recs(pend)[0])


@app.post("/api/admin/etl")
@rol("admin")
def correr_etl(u):
    p = subprocess.run(  # noqa: S603 - argumentos fijos, sin datos del usuario
        [sys.executable, f"{B}/etl/etl_elite_retail.py"], capture_output=True, text=True, timeout=900
    )
    CACHE.clear()  # el DW cambió: invalidar lecturas guardadas
    return jsonify(ok=p.returncode == 0, salida=(p.stdout + p.stderr).strip()[-600:])


# ---------------- UMA · asistente de voz y chat (todos los roles) ----------------
USO_UMA = {}  # usuario -> marcas de tiempo (máx. 20 preguntas por minuto)


@app.post("/api/uma")
@rol("vendedor", "encargado", "compras", "gerente", "admin")
def preguntar_uma(u):
    d = request.get_json(silent=True) or {}
    pregunta = str(d.get("pregunta", "")).strip()[:500]
    if not pregunta:
        raise EntradaInvalida("Escribe o di una pregunta.")
    hist = [dict(de="yo" if m.get("de") == "yo" else "uma", texto=str(m.get("texto", ""))[:800])
            for m in (d.get("historial") or [])[-6:] if isinstance(m, dict)]
    ahora = time.monotonic()
    marcas = [t for t in USO_UMA.get(u["usuario"], []) if ahora - t < 60]
    if len(marcas) >= 20:
        return jsonify(codigo=429, error="Demasiadas preguntas seguidas. Espera un minuto."), 429
    USO_UMA[u["usuario"]] = marcas + [ahora]
    R = json.load(open(f"{B}/analisis/resultados.json"))
    IA = json.load(open(f"{B}/analisis/ia_resultados.json"))
    h = uma.Herramientas(u, Q, R, IA, _ventas_vs_meta)
    r = uma.responder(env, h, pregunta, hist, str(d.get("motor", "auto")))
    log.info("UMA %s motor=%s herramientas=%s fallos=%s", u["usuario"], r.get("motor"), r.get("herramientas"), r.get("fallos"))
    r.pop("fallos", None)
    return jsonify(r)


@app.get("/api/uma/estado")
@rol("vendedor", "encargado", "compras", "gerente", "admin")
def estado_uma(u):
    return jsonify(gemini=bool(env.get("GEMINI_API_KEY")), ollama_modelo=env.get("OLLAMA_MODELO", "qwen3:4b-instruct-2507-q4_K_M"))


# API versionada (ISO 25010 compatibilidad): /api/v1/... apunta a las mismas vistas que /api/...
for _r in [r for r in app.url_map.iter_rules() if r.rule.startswith("/api/")]:
    app.add_url_rule(
        "/api/v1/" + _r.rule[5:],
        endpoint=_r.endpoint + "_v1",
        view_func=app.view_functions[_r.endpoint],
        methods=_r.methods - {"HEAD", "OPTIONS"},
    )

if __name__ == "__main__":
    app.run(host=env.get("APP_HOST", "127.0.0.1"), port=int(env.get("APP_PORT", 8800)), debug=False)
