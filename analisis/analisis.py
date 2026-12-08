"""Análisis estadístico sobre el DW cargado con el DATASET OFICIAL DEL CASO (Elite Retail Transaction Dataset - UK, Kaggle, 2025).
Genera: analisis/resultados.json · analisis/graficos/*.png · analisis/regresion_detalle.txt · analisis/clientes_rfm.csv
"""

import os
import sys
import json
import warnings
import decimal
import numpy as np
import pandas as pd
import pymssql
import statsmodels.formula.api as smf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import linprog

warnings.filterwarnings("ignore")
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, f"{B}/app")
from seguridad import ETL_REQUERIDAS, cargar_config  # noqa: E402

env = cargar_config(f"{B}/.env", ETL_REQUERIDAS)  # variables de entorno primero, .env como respaldo
c = pymssql.connect(
    server=env["MSSQL_HOST"],
    port=env["MSSQL_PORT"],
    user=env["MSSQL_ETL_USER"],
    password=env["MSSQL_ETL_PASSWORD"],
    database="DW_Elite_Retail_Destino",
)


def Q(s):
    df = pd.read_sql(s, c)
    for col in df.columns:
        if df[col].map(lambda x: isinstance(x, decimal.Decimal)).any():
            df[col] = df[col].astype(float)
    return df


G = f"{B}/analisis/graficos"
os.makedirs(G, exist_ok=True)
for fn in os.listdir(G):
    os.remove(f"{G}/{fn}")
R = {"fuente": "Elite Retail Transaction Dataset - UK (dataset oficial del caso, Kaggle, CC BY 4.0) · ventas 01/01/2025 – 30/12/2025"}

# ---------- 1. KPIs ----------
k = Q("""SELECT SUM(sales_amount) ventas, SUM(gross_margin) margen, SUM(cost_amount) costo, COUNT(*) transacciones, SUM(quantity) unidades,
         COUNT(DISTINCT cliente_key) clientes, COUNT(DISTINCT producto_key) productos FROM fact_ventas""").iloc[0]
h = (
    Q(
        "SELECT CASE WHEN mes<=6 THEN 1 ELSE 2 END s, SUM(sales_amount) v FROM fact_ventas f JOIN dim_tiempo t ON t.tiempo_key=f.tiempo_key GROUP BY CASE WHEN mes<=6 THEN 1 ELSE 2 END"
    )
    .set_index("s")
    .v
)
R["kpis"] = dict(
    ventas=round(k.ventas),
    margen=round(k.margen),
    margen_pct=round(100 * k.margen / k.ventas, 1),
    transacciones=int(k.transacciones),
    ticket_promedio=round(k.ventas / k.transacciones, 2),
    unidades=int(k.unidades),
    clientes=int(k.clientes),
    productos=int(k.productos),
    crecimiento_pct=round(100 * (h[2] / h[1] - 1), 1),
)

# ---------- 2. Calidad de datos (hallazgos del ETL) ----------
cal = Q(
    "SELECT tabla_origen tabla, motivo, accion, COUNT(*) filas FROM etl_rechazos GROUP BY tabla_origen, motivo, accion ORDER BY filas DESC"
)
cal["pct"] = cal.apply(
    lambda r: round(
        100 * r.filas / (k.transacciones if r.tabla == "sales_raw_oltp" else (100000 if r.tabla == "customers_master" else 20)), 1
    ),
    axis=1,
)
R["calidad"] = dict(
    problemas=cal.to_dict("records"),
    ventas_con_algun_problema_pct=round(
        100 * Q("SELECT COUNT(DISTINCT clave_origen) n FROM etl_rechazos WHERE tabla_origen='sales_raw_oltp'").n[0] / k.transacciones, 1
    ),
)

# ---------- 3. Exploratorio ----------
mes = Q(
    "SELECT tiempo_key, SUM(sales_amount) ventas, SUM(gross_margin) margen, COUNT(*) transacciones FROM fact_ventas GROUP BY tiempo_key ORDER BY tiempo_key"
)
tie = Q("""SELECT t.store_id, t.store_name tienda, t.store_type tipo, t.region, t.square_footage m2, SUM(sales_amount) ventas, SUM(gross_margin) margen, COUNT(*) transacciones
           FROM fact_ventas f JOIN dim_tienda t ON t.tienda_key=f.tienda_key GROUP BY t.store_id, t.store_name, t.store_type, t.region, t.square_footage ORDER BY ventas DESC""")
tie["ventas_m2"] = (tie.ventas / tie.m2).round(0)
tie["part_pct"] = (100 * tie.ventas / tie.ventas.sum()).round(2)
cat = Q("""SELECT p.category_name categoria, SUM(sales_amount) ventas, SUM(gross_margin) margen, SUM(quantity) unidades FROM fact_ventas f JOIN dim_producto p ON p.producto_key=f.producto_key
           GROUP BY p.category_name ORDER BY ventas DESC""")
cat["margen_pct"] = (100 * cat.margen / cat.ventas).round(1)
cat["part_pct"] = (100 * cat.ventas / cat.ventas.sum()).round(1)
prov = Q("""SELECT pr.company_name proveedor, pr.country pais, pr.payment_terms condiciones, SUM(sales_amount) ventas, SUM(cost_amount) costo, SUM(gross_margin) margen
            FROM fact_ventas f JOIN dim_proveedor pr ON pr.proveedor_key=f.proveedor_key GROUP BY pr.company_name, pr.country, pr.payment_terms ORDER BY ventas DESC""")
prov["margen_pct"] = (100 * prov.margen / prov.ventas).round(1)
prod = Q("""SELECT p.product_id, p.sku_code, p.product_name, p.category_name, p.is_active, MAX(f.unit_price) precio,
    MAX(f.unit_cost) costo, SUM(quantity) unidades, SUM(sales_amount) ventas, SUM(gross_margin) margen
            FROM fact_ventas f JOIN dim_producto p ON p.producto_key=f.producto_key GROUP BY p.product_id, p.sku_code, p.product_name, p.category_name, p.is_active ORDER BY ventas DESC""")
prod["acum"] = prod.ventas.cumsum() / prod.ventas.sum()
prod["margen_pct"] = 100 * prod.margen / prod.ventas
emp = Q("""SELECT e.staff_id, e.staff_name, e.job_title, SUM(sales_amount) ventas, COUNT(*) transacciones FROM fact_ventas f JOIN dim_empleado e ON e.empleado_key=f.empleado_key
           GROUP BY e.staff_id, e.staff_name, e.job_title""")
pago = Q(
    "SELECT mp.payment_method_name metodo, SUM(sales_amount) ventas, COUNT(*) transacciones FROM fact_ventas f JOIN "
    "dim_metodo_pago mp ON mp.metodo_pago_key=f.metodo_pago_key GROUP BY mp.payment_method_name"
)
fid = Q(
    "SELECT c.loyalty_tier_name nivel, SUM(sales_amount) ventas, COUNT(DISTINCT f.cliente_key) clientes FROM fact_ventas f JOIN "
    "dim_cliente c ON c.cliente_key=f.cliente_key GROUP BY c.loyalty_tier_name"
)
fid["ventas_por_cliente"] = (fid.ventas / fid.clientes).round(0)
R["tiendas"] = dict(
    mejor=tie.iloc[0][["tienda", "tipo", "ventas"]].to_dict(),
    peor=tie.iloc[-1][["tienda", "tipo", "ventas"]].to_dict(),
    dif_mejor_peor_pct=round(100 * (tie.ventas.max() / tie.ventas.min() - 1), 1),
    m2_max_min=round(tie.m2.max() / tie.m2.min(), 1),
    ventas_m2_max=tie.sort_values("ventas_m2").iloc[-1][["tienda", "ventas_m2", "m2"]].to_dict(),
    ventas_m2_min=tie.sort_values("ventas_m2").iloc[0][["tienda", "ventas_m2", "m2"]].to_dict(),
)
R["pareto_productos"] = dict(
    pct_productos_80_ventas=round(100 * (prod.acum <= 0.8).sum() / len(prod), 1),
    top10=prod.head(10)[["sku_code", "product_name", "categoria" if False else "category_name", "ventas"]].round(0).to_dict("records"),
)
R["inactivos"] = dict(
    productos=int((prod.is_active == 0).sum()),
    ventas=round(prod[prod.is_active == 0].ventas.sum()),
    pct=round(100 * prod[prod.is_active == 0].ventas.sum() / prod.ventas.sum(), 1),
)
R["margen_rango_productos"] = dict(
    min=round(prod.margen_pct.min(), 1), max=round(prod.margen_pct.max(), 1), bajo_60=int((prod.margen_pct < 60).sum())
)
R["fidelidad"] = fid.to_dict("records")
R["pago"] = pago.to_dict("records")
R["empleados"] = dict(
    n=len(emp),
    cv_pct=round(100 * emp.ventas.std() / emp.ventas.mean(), 1),
    mejor=emp.sort_values("ventas").iloc[-1][["staff_name", "job_title", "ventas"]].to_dict(),
    por_cargo=emp.groupby("job_title").ventas.sum().round(0).to_dict(),
)
R["variacion_mensual_cv_pct"] = round(100 * (mes.ventas / mes.ventas.mean()).std(), 1)

# ---------- 4. Regresión 1: ventas mensuales por tienda ~ tamaño + tipo + región + mes ----------
mt = Q("""SELECT t.store_id, t.store_type tipo, t.region, t.square_footage m2, f.tiempo_key, SUM(sales_amount) ventas FROM fact_ventas f
          JOIN dim_tienda t ON t.tienda_key=f.tienda_key GROUP BY t.store_id, t.store_type, t.region, t.square_footage, f.tiempo_key""")
mt["m2_miles"] = mt.m2 / 1000
mt["mes"] = (mt.tiempo_key % 100).astype(str)
r1 = smf.ols("ventas ~ m2_miles + C(tipo) + C(region) + C(mes)", data=mt).fit()
R["regresion_tiendas"] = dict(
    r2=round(r1.rsquared, 3),
    r2_aj=round(r1.rsquared_adj, 3),
    n=int(r1.nobs),
    p_modelo=round(r1.f_pvalue, 4),
    coef_m2=round(r1.params["m2_miles"]),
    p_m2=round(r1.pvalues["m2_miles"], 3),
    significativos=[k_ for k_, p_ in r1.pvalues.items() if p_ < 0.05 and k_ != "Intercept"],
)
# ---------- 5. Regresión 2: demanda vs precio (por producto) ----------
pr = prod[prod.unidades > 0].copy()
pr["lq"] = np.log(pr.unidades)
pr["lp"] = np.log(pr.precio)
r2 = smf.ols("lq ~ lp + C(category_name)", data=pr).fit()
R["regresion_precio"] = dict(
    elasticidad=round(r2.params["lp"], 3),
    p=round(r2.pvalues["lp"], 3),
    r2=round(r2.rsquared, 3),
    n=int(r2.nobs),
    lectura=(
        "El precio NO explica cuánto se vende de cada producto (p ≥ 0,05)"
        if r2.pvalues["lp"] >= 0.05
        else f"Elasticidad {r2.params['lp']:.2f}"
    ),
)
# ---------- 6. Regresión 3: ventas diarias ~ día de semana + mes ----------
d = Q("SELECT fecha_venta f, SUM(sales_amount) v FROM fact_ventas GROUP BY fecha_venta")
d["f"] = pd.to_datetime(d.f)
d["dia"] = d.f.dt.day_name()
d["mes"] = d.f.dt.month.astype(str)
r3 = smf.ols("v ~ C(dia) + C(mes)", data=d).fit()
R["regresion_diaria"] = dict(
    r2=round(r3.rsquared, 3), n=int(r3.nobs), p_modelo=round(r3.f_pvalue, 4), cv_diario_pct=round(100 * d.v.std() / d.v.mean(), 1)
)
with open(f"{B}/analisis/regresion_detalle.txt", "w") as fh:
    fh.write(
        "REGRESIÓN 1 · ventas mensuales por tienda\n"
        + str(r1.summary())
        + "\n\nREGRESIÓN 2 · log(unidades) ~ log(precio) + categoría\n"
        + str(r2.summary())
        + "\n\nREGRESIÓN 3 · ventas diarias ~ día + mes\n"
        + str(r3.summary())
    )

# ---------- 7. Marketing: RFM ----------
cf = Q("""SELECT c.customer_id, c.loyalty_tier_name nivel, MAX(fecha_venta) ult, COUNT(*) frec, SUM(sales_amount) monto
          FROM fact_ventas f JOIN dim_cliente c ON c.cliente_key=f.cliente_key GROUP BY c.customer_id, c.loyalty_tier_name ORDER BY c.customer_id""")  # orden fijo: rank(method="first") reproducible
ref = pd.Timestamp("2025-12-31")
cf["rec"] = (ref - pd.to_datetime(cf.ult)).dt.days
cf["R"] = pd.qcut(cf.rec.rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
cf["F"] = pd.qcut(cf.frec.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
cf["M"] = pd.qcut(cf.monto.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
cf["segmento"] = np.select(
    [(cf.R >= 3) & (cf.F >= 3) & (cf.M >= 3), (cf.R <= 2) & (cf.F >= 3), (cf.R >= 3) & (cf.F <= 2), cf.R == 1],
    ["Campeones", "En riesgo (eran buenos)", "Nuevos / prometedores", "Perdidos"],
    "Necesitan atención",
)
seg = (
    cf.groupby("segmento")
    .agg(clientes=("customer_id", "count"), ventas=("monto", "sum"), recencia_media=("rec", "mean"))
    .reset_index()
    .sort_values("ventas", ascending=False)
)
seg["pct_ventas"] = (100 * seg.ventas / seg.ventas.sum()).round(1)
seg["pct_clientes"] = (100 * seg.clientes / seg.clientes.sum()).round(1)
R["segmentos"] = seg.round(0).to_dict("records")
t20 = cf.monto.sort_values(ascending=False)
R["pct_ventas_top20_clientes"] = round(100 * t20.head(int(len(t20) * 0.2)).sum() / t20.sum(), 1)
R["clientes_sin_compra"] = int(100000 - len(cf))
R["nivel_vs_gasto"] = (
    "El nivel de fidelidad no se corresponde con el gasto"
    if fid.ventas_por_cliente.max() / fid.ventas_por_cliente.min() < 1.1
    else "El nivel de fidelidad sí diferencia el gasto"
)
cf[["customer_id", "nivel", "segmento", "rec", "frec", "monto"]].to_csv(f"{B}/analisis/clientes_rfm.csv", index=False)

# ---------- 8. Escenario (costos reales) ----------
top3 = prov.head(3)
extra = top3.costo.sum() * 0.10
R["escenario_costo_10"] = dict(
    proveedores=list(top3.proveedor),
    margen_actual=round(k.margen),
    perdida=round(extra),
    margen_pct_nuevo=round(100 * (k.margen - extra) / k.ventas, 1),
)
R["proveedores"] = dict(n=len(prov), paises=int(prov.pais.nunique()), top3_pct=round(100 * top3.ventas.sum() / prov.ventas.sum(), 1))

# ---------- 9. Optimización: presupuesto de promoción (programación lineal) ----------
co = cat.copy()
co["ret"] = 2 * co.margen_pct / 100 - 1
Bp = 500000
n = len(co)
res = linprog(-co.ret.values, A_ub=[np.ones(n)], b_ub=[Bp], bounds=[(25000, 100000)] * n, method="highs")
co["presupuesto"] = res.x.round(0)
R["optimizacion"] = dict(
    presupuesto=Bp,
    supuesto="1 £ de promoción genera 2 £ de ventas adicionales con el margen real de la categoría; entre 25.000 y 100.000 £ por categoría",
    margen_neto_optimo=round(-res.fun),
    margen_neto_uniforme=round((Bp / n * co.ret).sum()),
    reparto=co[["categoria", "margen_pct", "presupuesto"]].to_dict("records"),
)

# ---------- 10. Fase 4: indicadores financieros, de marketing y evaluación de alternativas ----------
mg = k.margen / k.ventas
h = Q("""SELECT c.customer_id, MAX(CASE WHEN MONTH(fecha_venta)<=6 THEN 1 ELSE 0 END) h1, MAX(CASE WHEN MONTH(fecha_venta)>6 THEN 1 ELSE 0 END) h2
         FROM fact_ventas f JOIN dim_cliente c ON c.cliente_key=f.cliente_key GROUP BY c.customer_id""")
ret = h[(h.h1 == 1) & (h.h2 == 1)].shape[0] / max(1, (h.h1 == 1).sum())
gasto_anual = cf.monto.mean()
vida = 1 / max(0.05, 1 - ret)  # vida esperada (años) = 1 / tasa de abandono
R["fin_mkt"] = dict(
    margen_bruto_pct=round(100 * mg, 1),
    ventas_por_empleado=round(k.ventas / len(emp)),
    ventas_por_m2=round(tie.ventas.sum() / tie.m2.sum()),
    frecuencia_media=round(cf.frec.mean(), 1),
    gasto_anual_cliente=round(gasto_anual),
    retencion_pct=round(100 * ret, 1),
    clv=round(gasto_anual * mg * min(vida, 5)),
    clv_supuesto="CLV = gasto anual × margen × vida esperada (1 / abandono, máx. 5 años)",
)
enr = seg.set_index("segmento").loc["En riesgo (eran buenos)"]
gp = cf[cf.nivel.isin(["Gold", "Platinum"])].monto.sum()
ALT = [  # (alternativa, inversión £, beneficio anual en margen £, riesgo 1-5 (5=bajo), facilidad 1-5, supuesto)
    (
        "Validar en caja empleado + tienda + producto activo",
        60000,
        k.ventas * 0.005 * mg,
        4,
        4,
        "desarrollo en el TPS £ 60k; permite metas y comisiones reales → +0,5 % de ventas",
    ),
    (
        "Reactivar clientes «en riesgo»",
        enr.clientes * 50,
        enr.ventas * 0.10 * mg,
        4,
        5,
        "£ 50 por cliente (llamada + descuento); se recupera el 10 % de su gasto",
    ),
    ("Rediseñar programa de fidelidad", gp * 0.01, gp * 0.02 * mg, 3, 3, "beneficios = 1 % de ventas Gold/Platinum; suben su gasto 2 %"),
    (
        "Consolidar proveedores (100 → 40)",
        80000,
        (k.ventas - k.margen) * 0.03,
        2,
        2,
        "negociación y transición £ 80k; ahorro 3 % del costo de compra",
    ),
    (
        "Cerrar / reducir la tienda con menor venta por m²",
        250000,
        1200000,
        2,
        1,
        "costo de cierre £ 250k; ahorro de alquiler y personal ≈ £ 1,2 M/año, ventas se trasladan a otras tiendas",
    ),
]
alt = pd.DataFrame(ALT, columns=["alternativa", "inversion", "beneficio", "riesgo", "facilidad", "supuesto"])
alt["roi_pct"] = (100 * (alt.beneficio - alt.inversion) / alt.inversion).round(0)
alt["n_roi"] = 1 + 4 * (alt.roi_pct - alt.roi_pct.min()) / (alt.roi_pct.max() - alt.roi_pct.min())
alt["puntaje"] = (0.5 * alt.n_roi + 0.25 * alt.riesgo + 0.25 * alt.facilidad).round(2)  # matriz multicriterio
alt = alt.sort_values("puntaje", ascending=False)
R["alternativas"] = dict(
    criterios="Puntaje = 50 % ROI (normalizado 1-5) + 25 % riesgo bajo + 25 % facilidad",
    supuestos_declarados=True,
    tabla=alt.drop(columns="n_roi").round(0).assign(puntaje=alt.puntaje).to_dict("records"),
)

# ---------- Gráficos ----------
plt.rcParams.update({"figure.dpi": 140, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
AZ = "#b45309"


def save(fig, fn):
    fig.tight_layout()
    fig.savefig(f"{G}/{fn}.png")
    plt.close(fig)


fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.bar(mes.tiempo_key.astype(str), mes.ventas / 1e6, color=AZ)
ax.set_title("Ventas mensuales 2025 (millones de £)")
plt.xticks(rotation=45)
save(fig, "01_ventas_mensuales")
fig, ax = plt.subplots(figsize=(7, 4.2))
t2 = tie.sort_values("ventas_m2")
ax.barh(t2.tienda.str.replace("Elite Retail - ", ""), t2.ventas_m2, color=AZ)
ax.set_title("Ventas por m² por tienda (£)")
save(fig, "02_tiendas_m2")
fig, ax = plt.subplots(figsize=(7, 3.6))
c2 = cat.sort_values("margen_pct")
ax.barh(c2.categoria, c2.margen_pct, color=AZ)
ax.set_title("Margen bruto % por categoría (costos reales)")
save(fig, "03_categorias")
fig, ax = plt.subplots(figsize=(6.5, 3.6))
ax.scatter(tie.m2, tie.ventas / 1e6, color=AZ)
for r in tie.itertuples():
    ax.annotate(str(r.store_id), (r.m2, r.ventas / 1e6), fontsize=7)
ax.set_xlabel("Tamaño de la tienda (m²)")
ax.set_ylabel("Ventas 2025 (millones £)")
ax.set_title(f"Tamaño vs ventas · sin relación (p = {r1.pvalues['m2_miles']:.2f})")
save(fig, "04_tamano_vs_ventas")
fig, ax = plt.subplots(figsize=(7, 3.6))
q = cal[cal.tabla == "sales_raw_oltp"]
ax.barh(q.motivo, q.pct, color="#dc2626")
ax.set_title("% de ventas con problemas de calidad")
save(fig, "05_calidad")
fig, ax = plt.subplots(figsize=(6.5, 3.4))
s2 = seg.sort_values("ventas")
ax.barh(s2.segmento, s2.pct_ventas, color=AZ)
ax.set_title("Segmentos RFM: % de ventas")
save(fig, "06_rfm")
fig, ax = plt.subplots(figsize=(8.5, 3.4))
a2 = alt.sort_values("puntaje")
ax.barh(a2.alternativa.str.slice(0, 52), a2.puntaje, color=AZ)
ax.set_title("Evaluación multicriterio de alternativas (puntaje 1-5)")
save(fig, "07_alternativas")

json.dump(R, open(f"{B}/analisis/resultados.json", "w"), ensure_ascii=False, indent=2, default=float)
for nm, df in dict(ventas_mes=mes, tiendas=tie, categorias=cat, proveedores=prov, empleados=emp).items():
    df.to_csv(f"{B}/analisis/{nm}.csv", index=False)
for x in [
    "kpis",
    "calidad",
    "tiendas",
    "regresion_tiendas",
    "regresion_precio",
    "regresion_diaria",
    "pareto_productos",
    "inactivos",
    "pct_ventas_top20_clientes",
    "segmentos",
    "fidelidad",
    "empleados",
    "variacion_mensual_cv_pct",
    "proveedores",
    "escenario_costo_10",
    "margen_rango_productos",
    "clientes_sin_compra",
]:
    print(x, json.dumps(R[x], ensure_ascii=False, default=float)[:600])
