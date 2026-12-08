"""Diagramas del informe y la presentación: arquitectura, modelo estrella e Ishikawa (salida: informe/img/diag_*.png)."""
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
O = os.path.dirname(os.path.abspath(__file__)) + "/img"; INK, ACC, MUT, BG = "#1c1917", "#c2410c", "#78716c", "#f5f5f4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
def box(ax, x, y, w, h, t, sub="", fc=BG, ec=INK, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2 + (0.12 if sub else 0), t, ha="center", va="center", fontweight="bold" if bold else "normal", color=INK, fontsize=9.5)
    if sub: ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha="center", va="center", color=MUT, fontsize=7.5)
def arrow(ax, a, b, c=INK): ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.3))
def lienzo(w, h): fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off"); return fig, ax

# 1. Arquitectura (capas bronce / plata / oro)
fig, ax = lienzo(12, 4.2)
etapas = [(0.2, "TPS ventas", "SQL Server · 7 tablas"), (2.6, "Bronce", "datos crudos tal cual"), (5.0, "Plata", "ETL: valida, marca, bitácora"),
          (7.4, "Oro · DW", "modelo estrella"), (9.8, "App por rol", "3 roles · Flask")]
for x, t, s in etapas: box(ax, x, 2.2, 2.0, 1.1, t, s, fc="#fff7ed" if t.startswith("Oro") else BG)
for i in range(4): arrow(ax, (etapas[i][0] + 2.0, 2.75), (etapas[i + 1][0], 2.75))
box(ax, 9.8, 0.4, 2.0, 1.0, "Decisión", "compras → gerente", bold=True)
arrow(ax, (10.8, 2.2), (10.8, 1.4))
box(ax, 4.2, 0.4, 3.6, 1.0, "Retroalimentación", "la decisión se mide con datos nuevos", fc="#fff7ed", ec=ACC)
arrow(ax, (9.8, 0.9), (7.8, 0.9), ACC); arrow(ax, (4.2, 0.9), (1.2, 2.2), ACC)
ax.text(6, 3.85, "Arquitectura de la solución · ETL nocturno automático · ISO 22301: bitácora, respaldo diario, RTO 4 h / RPO 24 h", ha="center", color=MUT, fontsize=8.5)
fig.savefig(f"{O}/diag_arquitectura.png", dpi=160, bbox_inches="tight"); plt.close(fig)

# 2. Modelo estrella
fig, ax = lienzo(10, 6.4)
box(ax, 3.9, 2.6, 2.2, 1.3, "fact_ventas", "cantidad · precio · costo · margen", fc="#fff7ed", ec=ACC)
dims = [(0.3, 5.0, "dim_tiempo"), (3.9, 5.0, "dim_tienda"), (7.5, 5.0, "dim_producto"), (0.3, 2.65, "dim_cliente"), (7.5, 2.65, "dim_proveedor"),
        (0.3, 0.3, "dim_empleado"), (3.9, 0.3, "dim_metodo_pago"), (7.5, 0.3, "hechos nuevos*")]
for x, y, t in dims:
    box(ax, x, y, 2.2, 1.0, t, "inventario · devoluciones · metas" if "*" in t else "", ec=ACC if "*" in t else INK)
    sx = x + 2.2 if x < 1 else (x if x > 7 else x + 1.1); sy = y + 0.5 if x != 3.9 else (y if y > 3 else y + 1.0)
    tx = 3.9 if x < 1 else (6.1 if x > 7 else 5.0); ty = 3.25 if y == 2.65 else (3.9 if y > 3 else 2.6)
    if "*" not in t: arrow(ax, (sx, sy), (tx, ty))
ax.text(5, 6.25, "Modelo estrella del docente (1 hecho, 7 dimensiones) · * mejoras: hechos nuevos que comparten las mismas dimensiones", ha="center", color=MUT, fontsize=8.5)
fig.savefig(f"{O}/diag_estrella.png", dpi=160, bbox_inches="tight"); plt.close(fig)

# 3. Ishikawa
fig, ax = lienzo(12, 5)
ax.plot([0.5, 9.3], [2.5, 2.5], color=INK, lw=2); box(ax, 9.3, 1.8, 2.5, 1.4, "Decisiones sin", "información confiable", fc="#fff7ed", ec=ACC)
causas = [("Datos", ["95 % empleado de otra tienda", "productos inactivos vendidos", "emails repetidos"]), ("Tecnología", ["DW vacío, sin ETL", "TPS no valida en caja", "sin bitácora ni respaldo"]),
          ("Procesos", ["sin conteo de inventario", "sin registro de devoluciones", "precio cobrado no se guarda"]),
          ("Gestión", ["sin metas ni requisitos", "gerentes de tienda inexistentes", "fidelidad no diferencia"]), ("Legal", ["datos personales en el DW"]), ("Personas", ["sin responsable de la calidad del dato"])]
for i, (cat, items) in enumerate(causas):
    x = 1.2 + (i % 3) * 2.8; arriba = i < 3; y0 = 4.4 if arriba else 0.6
    ax.plot([x, x + 1.2], [y0, 2.5], color=INK, lw=1.2); ax.text(x, y0 + (0.18 if arriba else -0.25), cat, fontweight="bold", color=ACC, ha="center")
    for j, it in enumerate(items): ax.text(x + 0.2 + j * 0.25, (y0 - 0.45 - j * 0.38) if arriba else (y0 + 0.45 + j * 0.38), "· " + it, fontsize=7.5, color=INK)
fig.savefig(f"{O}/diag_ishikawa.png", dpi=160, bbox_inches="tight"); plt.close(fig)

# 4. UML · casos de uso
from matplotlib.patches import Ellipse
def actor(ax, x, y, t):
    ax.add_patch(plt.Circle((x, y + 0.55), 0.14, fill=False, ec=INK, lw=1.2)); ax.plot([x, x], [y + 0.41, y + 0.05], color=INK, lw=1.2)
    ax.plot([x - 0.2, x + 0.2], [y + 0.3, y + 0.3], color=INK, lw=1.2); ax.plot([x, x - 0.18], [y + 0.05, y - 0.2], color=INK, lw=1.2); ax.plot([x, x + 0.18], [y + 0.05, y - 0.2], color=INK, lw=1.2)
    ax.text(x, y - 0.4, t, ha="center", va="top", fontsize=8.5, fontweight="bold")
fig, ax = lienzo(12, 8.2)
ax.add_patch(FancyBboxPatch((2.4, 0.2), 7.2, 7.6, boxstyle="square,pad=0", fc="white", ec=INK, lw=1.2)); ax.text(6, 7.55, "Sistema de soporte a decisiones · Elite Retail", ha="center", fontweight="bold")
cu = {"login": (6, 6.9, "Iniciar sesión"), "desemp": (4.2, 6.0, "Ver desempeño y meta"), "contact": (4.2, 5.1, "Ver clientes a contactar"),
      "conteo": (4.2, 4.2, "Registrar conteo de inventario"), "devol": (4.2, 3.3, "Registrar devolución"), "prov": (7.8, 6.0, "Analizar proveedores y categorías"),
      "kpi": (7.8, 5.1, "Consultar KPIs y hallazgos"), "matriz": (7.8, 4.2, "Evaluar alternativas (matriz)"), "modelos": (7.8, 3.3, "Ver modelos estadísticos"),
      "etl": (6, 2.2, "Ejecutar carga ETL"), "bitac": (6, 1.0, "Revisar bitácora y calidad")}
for k, (x, y, t) in cu.items():
    ax.add_patch(Ellipse((x, y), 3.1, 0.62, fc=BG, ec=INK, lw=1)); ax.text(x, y, t, ha="center", va="center", fontsize=7.8)
acts = {"Vendedor": (0.9, 5.6, ["desemp", "contact"]), "Encargado": (0.9, 3.4, ["desemp", "conteo", "devol"]), "Compras": (11.1, 6.2, ["prov", "modelos"]),
        "Gerente": (11.1, 4.0, ["kpi", "matriz", "modelos", "prov"]), "Administrador": (0.9, 1.3, ["etl", "bitac"]), "ETL nocturno\n(sistema)": (11.1, 1.3, ["etl"])}
for n, (x, y, us) in acts.items():
    actor(ax, x, y, n)
    for u in us + (["login"] if "sistema" not in n else []):
        ux, uy, _ = cu[u]; ax.plot([x + (0.3 if x < 6 else -0.3), ux + (-1.55 if x < 6 else 1.55)], [y + 0.3, uy], color=MUT, lw=0.7)
fig.savefig(f"{O}/diag_casos_uso.png", dpi=160, bbox_inches="tight"); plt.close(fig)

# 5. UML · secuencia: registrar conteo de inventario
fig, ax = lienzo(12, 6.6)
vidas = [(1.2, "Encargado"), (3.6, "App web"), (6.0, "Servidor Flask"), (8.4, "TPS (SQL Server)"), (10.8, "ETL → DW")]
for x, t in vidas: box(ax, x - 0.9, 5.8, 1.8, 0.6, t); ax.plot([x, x], [5.8, 0.2], color=MUT, lw=0.8, ls="--")
msgs = [(1.2, 3.6, 5.3, "1. busca producto"), (3.6, 6.0, 4.9, "2. GET /api/producto"), (6.0, 8.4, 4.5, "3. SELECT products_catalog"), (8.4, 6.0, 4.1, "4. lista de productos"),
        (1.2, 3.6, 3.6, "5. ingresa stock sistema / contado"), (3.6, 6.0, 3.2, "6. POST /api/conteo (valida rol)"), (6.0, 8.4, 2.8, "7. INSERT inventario_conteos"),
        (6.0, 1.2, 2.3, "8. «Conteo registrado»"), (10.8, 8.4, 1.4, "9. (noche) lee conteos nuevos"), (10.8, 10.8, 0.8, "10. carga fact_inventario + bitácora")]
for a, b, y, t in msgs:
    if a == b: ax.annotate("", (a + 0.05, y - 0.25), (a + 0.05, y), arrowprops=dict(arrowstyle="-|>", color=ACC, connectionstyle="arc3,rad=-1.2")); ax.text(a - 0.1, y - 0.12, t, ha="right", fontsize=7.8)
    else:
        ax.annotate("", (b, y), (a, y), arrowprops=dict(arrowstyle="-|>", color=ACC if b < a else INK, lw=1.1, ls="--" if (b < a and "noche" not in t) else "-"))
        ax.text((a + b) / 2, y + 0.08, t, ha="center", fontsize=7.8)
fig.savefig(f"{O}/diag_secuencia.png", dpi=160, bbox_inches="tight"); plt.close(fig)
# 6. Arquitectura de un DSS (Sprague, 1980) aplicada a Elite Retail
fig, ax = lienzo(12, 5.2)
box(ax, 0.3, 3.3, 3.4, 1.3, "Base de datos (DBMS)", "Data Warehouse · modelo estrella · ETL", fc="#fff7ed", ec=ACC)
box(ax, 4.3, 3.3, 3.4, 1.3, "Base de modelos (MBMS)", "regresiones · RFM · matriz · PL · IA", fc="#fff7ed", ec=ACC)
box(ax, 8.3, 3.3, 3.4, 1.3, "Base de conocimiento", "UMA: LLM con herramientas por rol", fc="#fff7ed", ec=ACC)
box(ax, 2.3, 1.4, 7.4, 1.1, "Interfaz de diálogo (DGMS)", "web por rol · app iPhone · voz y chat con UMA")
box(ax, 4.6, 0.0, 2.8, 0.9, "Quien decide", "gerente · compras · admin")
for x in (2.0, 6.0, 10.0): arrow(ax, (x, 3.3), (min(max(x, 2.6), 9.4), 2.5))
arrow(ax, (6.0, 1.4), (6.0, 0.9))
ax.text(6, 4.95, "Componentes de un DSS (Sprague, 1980) y dónde están en Elite Retail", ha="center", fontweight="bold")
fig.savefig(f"{O}/diag_dss.png", dpi=160, bbox_inches="tight"); plt.close(fig)
print("diagramas listos")
