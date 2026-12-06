"""Entrena los 3 modelos especialistas que usa UMA (la asistente) y guarda sus resultados.

  1. Pronóstico de ventas   · patrón estacional aprendido de un minorista REAL del Reino Unido (UCI Online Retail II)
  2. Riesgo de abandono     · clasificador (Gradient Boosting) entrenado con clientes reales (UCI), aplicado a Elite
  3. Detector de anomalías  · Isolation Forest sobre las líneas de venta de Elite (no necesita etiquetas)

Por qué datos externos: el dataset oficial es sintético (sorteado al azar), no tiene patrones que aprender.
Se demuestra entrenando el mismo clasificador con Elite: su AUC queda cerca de 0,5 (una moneda).

Salida: analisis/ia_resultados.json · analisis/ia/*.joblib
Uso:    .venv/bin/python analisis/ia_entrenar.py
"""

import os
import sys
import json
import decimal
import warnings
import joblib
import numpy as np
import pandas as pd
import pymssql
from sklearn.ensemble import GradientBoostingClassifier, IsolationForest
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, f"{B}/app")
from seguridad import ETL_REQUERIDAS, cargar_config  # noqa: E402

env = cargar_config(f"{B}/.env", ETL_REQUERIDAS)
c = pymssql.connect(server=env["MSSQL_HOST"], port=env["MSSQL_PORT"], user=env["MSSQL_ETL_USER"],
                    password=env["MSSQL_ETL_PASSWORD"], database="DW_Elite_Retail_Destino")
M = f"{B}/analisis/ia"
os.makedirs(M, exist_ok=True)
SEMILLA = 42


def Q(s):
    df = pd.read_sql(s, c)
    for col in df.columns:
        if df[col].map(lambda x: isinstance(x, decimal.Decimal)).any():
            df[col] = df[col].astype(float)
    return df


uci = pd.read_parquet(f"{B}/_archivo_version_anterior/uci/online_retail_ii.parquet")
uci = uci[(uci.Quantity > 0) & (uci.Price > 0)].copy()
uci["importe"] = uci.Quantity * uci.Price
uci["mes"] = uci.InvoiceDate.dt.to_period("M")

# ---------------- 1. PRONÓSTICO ----------------
serie = uci.groupby("mes").importe.sum()
serie = serie[(serie.index >= pd.Period("2009-12")) & (serie.index <= pd.Period("2011-11"))]  # 24 meses completos
ent, prueba = serie.iloc[:12], serie.iloc[12:]
indice = (ent / ent.mean()).groupby(ent.index.month).mean()  # cuánto vende cada mes frente al promedio


def pronosticar(historia, idx, meses, n=3):
    """nivel = promedio de los n últimos meses sin estacionalidad; pronóstico = nivel × índice del mes."""
    nivel = np.mean([historia.iloc[-k] / idx[historia.index[-k].month] for k in range(1, n + 1)])
    return [nivel * idx[m.month] for m in meses]


err_mod, err_ing = [], []
hist = ent.copy()
for per, real in prueba.items():
    err_mod.append(abs(pronosticar(hist, indice, [per])[0] - real) / real)
    err_ing.append(abs(hist.iloc[-1] - real) / real)  # método ingenuo: "igual que el mes pasado"
    hist = pd.concat([hist, pd.Series([real], index=[per])])
indice_final = (serie / serie.rolling(12, center=True, min_periods=6).mean()).groupby(serie.index.month).mean()
indice_final = indice_final / indice_final.mean()
joblib.dump(indice_final.to_dict(), f"{M}/indice_estacional.joblib")

ev = Q("""SELECT t.store_name tienda, f.tiempo_key, SUM(f.sales_amount) ventas FROM fact_ventas f
          JOIN dim_tienda t ON t.tienda_key=f.tienda_key GROUP BY t.store_name, f.tiempo_key""")
ev["mes"] = ev.tiempo_key.astype(str).map(lambda k: pd.Period(f"{k[:4]}-{k[4:]}"))
futuro = [pd.Period("2026-01"), pd.Period("2026-02"), pd.Period("2026-03")]
plano = pd.Series(1.0, index=range(1, 13))
pron_tiendas = []
for tienda, g in ev.groupby("tienda"):
    h = g.set_index("mes").ventas.sort_index()
    pron_tiendas.append(dict(tienda=tienda, ultimo_mes=round(h.iloc[-1]),
                             con_patron_real=[round(v) for v in pronosticar(h, indice_final, futuro, 12)],
                             sin_patron=[round(v) for v in pronosticar(h, plano, futuro, 12)]))
pron_tiendas.sort(key=lambda d: -d["con_patron_real"][0])
tot = ev.groupby("mes").ventas.sum().sort_index()
pronostico = dict(
    metodo="nivel del último año × índice estacional aprendido de un minorista real del Reino Unido (UCI)",
    meses=[str(m) for m in futuro],
    error_modelo_pct=round(100 * np.mean(err_mod), 1), error_ingenuo_pct=round(100 * np.mean(err_ing), 1),
    indice_estacional={int(k): round(v, 2) for k, v in indice_final.items()},
    total=dict(con_patron_real=[round(v) for v in pronosticar(tot, indice_final, futuro, 12)],
               sin_patron=[round(v) for v in pronosticar(tot, plano, futuro, 12)]),
    tiendas=pron_tiendas,
)

# ---------------- 2. RIESGO DE ABANDONO ----------------
VARS = ["recencia", "frecuencia", "monto", "antiguedad", "ticket"]


def rasgos(df):
    """Rasgos RFM en percentiles (0-1): así un modelo entrenado en una tienda se puede aplicar en otra."""
    x = df[VARS].rank(pct=True)
    return x.values


def rfm_uci(corte, ventana_dias=180):
    a = uci[uci["Customer ID"].notna() & (uci.InvoiceDate <= corte)]
    d = a.groupby("Customer ID").agg(ultima=("InvoiceDate", "max"), primera=("InvoiceDate", "min"),
                                     frecuencia=("Invoice", "nunique"), monto=("importe", "sum"))
    fin = corte + pd.Timedelta(days=ventana_dias)
    volvio = set(uci[(uci.InvoiceDate > corte) & (uci.InvoiceDate <= fin)]["Customer ID"].dropna())
    d["recencia"] = (corte - d.ultima).dt.days
    d["antiguedad"] = (corte - d.primera).dt.days
    d["ticket"] = d.monto / d.frecuencia
    d["se_fue"] = (~d.index.isin(volvio)).astype(int)
    return d


d_uci = rfm_uci(pd.Timestamp("2011-06-09"))
xa, xb, ya, yb = train_test_split(rasgos(d_uci), d_uci.se_fue.values, test_size=0.3, random_state=SEMILLA, stratify=d_uci.se_fue)
modelo = GradientBoostingClassifier(random_state=SEMILLA).fit(xa, ya)
auc_uci = roc_auc_score(yb, modelo.predict_proba(xb)[:, 1])
joblib.dump(dict(modelo=modelo, variables=VARS), f"{M}/riesgo_cliente.joblib")


def rfm_elite(corte):
    d = Q(f"""SELECT c.customer_id, c.loyalty_tier_name nivel,
                MAX(CASE WHEN f.fecha_venta<='{corte}' THEN f.fecha_venta END) ultima, MIN(f.fecha_venta) primera,
                COUNT(DISTINCT CASE WHEN f.fecha_venta<='{corte}' THEN f.sale_id END) frecuencia,
                SUM(CASE WHEN f.fecha_venta<='{corte}' THEN f.sales_amount ELSE 0 END) monto,
                MAX(CASE WHEN f.fecha_venta>'{corte}' THEN 1 ELSE 0 END) volvio
              FROM fact_ventas f JOIN dim_cliente c ON c.cliente_key=f.cliente_key WHERE c.customer_id<>0
              GROUP BY c.customer_id, c.loyalty_tier_name""")
    d = d[d.frecuencia > 0].copy()
    t = pd.Timestamp(corte)
    d["recencia"] = (t - pd.to_datetime(d.ultima)).dt.days
    d["antiguedad"] = (t - pd.to_datetime(d.primera)).dt.days
    d["ticket"] = d.monto / d.frecuencia
    d["se_fue"] = 1 - d.volvio
    return d


# prueba de honestidad: el mismo tipo de modelo entrenado SOLO con Elite (datos sintéticos)
d_el = rfm_elite("2025-06-30")
ea, eb, fa, fb = train_test_split(rasgos(d_el), d_el.se_fue.values, test_size=0.3, random_state=SEMILLA)
auc_elite = roc_auc_score(fb, GradientBoostingClassifier(random_state=SEMILLA).fit(ea, fa).predict_proba(eb)[:, 1])
auc_transf = roc_auc_score(d_el.se_fue, modelo.predict_proba(rasgos(d_el))[:, 1])

hoy = rfm_elite("2025-12-31")
hoy["riesgo"] = modelo.predict_proba(rasgos(hoy))[:, 1]
alto = hoy[hoy.riesgo >= 0.7].sort_values(["riesgo", "monto"], ascending=False)
riesgo = dict(
    modelo="Gradient Boosting (scikit-learn) con rasgos RFM en percentiles",
    entrenado_con=f"{len(d_uci):,} clientes reales del Reino Unido (UCI), corte 09/06/2011, ventana 180 días".replace(",", "."),
    auc_uci=round(auc_uci, 3), auc_solo_elite=round(auc_elite, 3), auc_aplicado_a_elite=round(auc_transf, 3),
    clientes_evaluados=len(hoy), en_riesgo_alto=len(alto), monto_en_riesgo=round(alto.monto.sum()),
    por_nivel=alto.groupby("nivel").size().to_dict(),
    top=[dict(customer_id=int(r.customer_id), nivel=r.nivel, riesgo=round(r.riesgo, 2), dias_sin_comprar=int(r.recencia),
              compras=int(r.frecuencia), total=round(r.monto)) for r in alto.head(200).itertuples()],
)

# ---------------- 3. ANOMALÍAS ----------------
lin = Q("""SELECT f.sale_detail_id, t.store_name tienda, p.product_name producto, f.fecha_venta, f.quantity, f.unit_price, f.unit_cost
           FROM fact_ventas f JOIN dim_tienda t ON t.tienda_key=f.tienda_key JOIN dim_producto p ON p.producto_key=f.producto_key""")
lin["precio_rel"] = lin.unit_price / lin.groupby("producto").unit_price.transform("median")
lin["margen_pct"] = np.where(lin.unit_price > 0, 1 - lin.unit_cost / lin.unit_price, 0)
X = lin[["quantity", "precio_rel", "margen_pct"]].values
iso = IsolationForest(n_estimators=150, contamination=0.005, random_state=SEMILLA, n_jobs=-1).fit(X)
lin["anomala"] = iso.predict(X) == -1
lin["puntaje"] = -iso.score_samples(X)
joblib.dump(iso, f"{M}/anomalias.joblib")
med = lin[["quantity", "precio_rel", "margen_pct"]].median()


def motivo(r):
    m = []
    if r.precio_rel > 1.3 or r.precio_rel < 0.7:
        m.append(f"precio {r.precio_rel:.1f}× lo normal")
    if r.quantity > 3 * med.quantity:
        m.append(f"{int(r.quantity)} unidades (lo normal es {int(med.quantity)})")
    if r.margen_pct < 0.2:
        m.append(f"margen de solo {100 * r.margen_pct:.0f} %")
    return ", ".join(m) or "combinación poco común"


an = lin[lin.anomala].sort_values("puntaje", ascending=False)
anomalias = dict(
    modelo="Isolation Forest (scikit-learn), 0,5 % de líneas más raras",
    lineas_revisadas=len(lin), anomalas=int(lin.anomala.sum()), importe_anomalo=round((an.quantity * an.unit_price).sum()),
    por_tienda=an.groupby("tienda").size().sort_values(ascending=False).to_dict(),
    top=[dict(linea=int(r.sale_detail_id), tienda=r.tienda, producto=r.producto, fecha=str(r.fecha_venta)[:10],
              cantidad=int(r.quantity), precio=round(r.unit_price, 2), motivo=motivo(r)) for r in an.head(30).itertuples()],
)

json.dump(dict(pronostico=pronostico, riesgo=riesgo, anomalias=anomalias), open(f"{B}/analisis/ia_resultados.json", "w"),
          ensure_ascii=False, indent=1, default=float)
print(f"Pronóstico: error {pronostico['error_modelo_pct']} % (ingenuo {pronostico['error_ingenuo_pct']} %)")
print(f"Riesgo: AUC UCI {auc_uci:.3f} · solo Elite {auc_elite:.3f} · aplicado a Elite {auc_transf:.3f} · alto riesgo {len(alto)}")
print(f"Anomalías: {anomalias['anomalas']} de {len(lin)} líneas")
