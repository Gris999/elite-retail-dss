"""Genera dos documentos con el mismo estilo del informe (estilo_latex.py):
  1. Guia_del_Proyecto.pdf  -> explica TODO lo que hicimos, en simple, para el grupo (cada técnica, cada gráfico, cada pantalla).
  2. Guia_Defensa.pdf       -> guion por integrante, demostración, números clave y preguntas probables.
Ejecutar:  .venv/bin/python informe/generar_guias.py
"""
import os, json, subprocess, shutil, sys
TIKZ = r"""\begin{figure}[H]\centering
\begin{tikzpicture}[font=\small, >=stealth,
  comp/.style={draw=acento, line width=0.9pt, fill=crema!45, rounded corners=4pt, align=center, minimum width=4.4cm, minimum height=1.7cm, inner sep=5pt},
  dial/.style={draw=tinta, line width=0.9pt, fill=gray!8, rounded corners=4pt, align=center, minimum width=13.6cm, minimum height=1.4cm},
  usu/.style={draw=oscuro, line width=0.9pt, fill=oscuro, text=white, rounded corners=4pt, align=center, minimum width=5cm, minimum height=1.2cm},
  flecha/.style={->, line width=0.9pt, color=tinta!80}]
\node[comp] (db) at (-4.6,0) {\textbf{Base de datos}\\[1pt]{\footnotesize\color{oscuro}DBMS}\\[3pt]{\footnotesize Data Warehouse en estrella}\\{\footnotesize ETL con control de calidad}};
\node[comp] (mb) at (0,0) {\textbf{Base de modelos}\\[1pt]{\footnotesize\color{oscuro}MBMS}\\[3pt]{\footnotesize regresiones, RFM, matriz}\\{\footnotesize programación lineal, IA}};
\node[comp] (kb) at (4.6,0) {\textbf{Base de conocimiento}\\[1pt]{\footnotesize\color{oscuro}Power, 2002}\\[3pt]{\footnotesize UMA: asistente con IA}\\{\footnotesize herramientas por rol}};
\node[dial] (ui) at (0,-2.5) {\textbf{Interfaz de diálogo} {\footnotesize\color{oscuro}(DGMS)}\\[3pt]{\footnotesize web por rol \quad·\quad app de iPhone \quad·\quad voz y chat con UMA}};
\node[usu] (us) at (0,-4.6) {\textbf{Quien decide}\\[2pt]{\footnotesize gerente \;·\; compras \;·\; administrador}};
\draw[flecha] (db.south) -- (db.south |- ui.north);
\draw[flecha] (mb.south) -- (ui.north);
\draw[flecha] (kb.south) -- (kb.south |- ui.north);
\draw[<->, line width=0.9pt, color=tinta!80] (ui.south) -- node[right, font=\footnotesize, text=tinta!70]{pregunta y recibe alternativas} (us.north);
\end{tikzpicture}
\caption{CAPT}\end{figure}"""
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_latex import preambulo, portada, INTEGRANTES

R = json.load(open(f"{B}/analisis/resultados.json")); IA = json.load(open(f"{B}/analisis/ia_resultados.json"))
K, Q, T, RT, RP, RD, O, AL, FM = R["kpis"], R["calidad"], R["tiendas"], R["regresion_tiendas"], R["regresion_precio"], R["regresion_diaria"], R["optimizacion"], R["alternativas"], R["fin_mkt"]
PB = {x["motivo"]: x for x in Q["problemas"]}; seg = {s["segmento"]: s for s in R["segmentos"]}
OUT = f"{B}/informe/latex"; os.makedirs(f"{OUT}/img", exist_ok=True)
for d in (f"{B}/informe/img", f"{B}/analisis/graficos"):
    for fn in os.listdir(d): shutil.copy(f"{d}/{fn}", f"{OUT}/img/{fn}")

f = lambda n: f"{n:,.0f}".replace(",", ".")
c = lambda x: str(x).replace(".", ",")          # coma decimal

def e(x):
    x = str(x)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        x = x.replace(a, b)
    return x

class Doc:
    def __init__(s): s.L = []
    def w(s, *t): s.L.extend(t)
    def cap(s, n, t):
        s.w(rf"\chapter[{e(t).upper()}]{{{e(t)}}}" if n == 0 else rf"\{'sub' * (n - 1)}section{{{e(t)}}}")
    def p(s, t): s.w(e(t), "")
    def b(s, t): s.w(rf"\textbf{{{e(t)}}}", "")
    def items(s, xs, env="itemize"): s.w(rf"\begin{{{env}}}", *[rf"\item {e(x)}" for x in xs], rf"\end{{{env}}}")
    def defs(s, xs):   # término: explicación
        s.w(r"\begin{itemize}", *[rf"\item \textbf{{{e(a)}}}: {e(b)}" for a, b in xs], r"\end{itemize}")
    def caja(s, t): s.w(rf"\caja{{{e(t)}}}")
    def fig(s, img, capt, width=0.9):
        s.w(r"\begin{figure}[H]\centering", rf"\includegraphics[width={width}\linewidth]{{{img}}}", rf"\caption{{{e(capt)}}}", r"\end{figure}")
    def tabla(s, cols, rows, spec=None, capt=None):
        spec = spec or ("X" * len(cols))
        s.w(r"\begin{table}[H]\centering\small")
        if capt: s.w(rf"\caption{{{e(capt)}}}")
        s.w(rf"\begin{{tabularx}}{{\linewidth}}{{{spec}}}", r"\toprule", " & ".join(rf"\textbf{{{e(x)}}}" for x in cols) + r" \\", r"\midrule")
        for r in rows: s.w(" & ".join(e(x) for x in r) + r" \\")
        s.w(r"\bottomrule", r"\end{tabularx}", r"\end{table}")
    def guardar(s, nombre, destino):
        s.w(r"\end{document}")
        open(f"{OUT}/{nombre}.tex", "w").write("\n".join(s.L))
        r = subprocess.run(["tectonic", "-X", "compile", f"{nombre}.tex"], cwd=OUT, capture_output=True, text=True)
        if r.returncode: print(r.stderr[-2500:])
        if os.path.exists(f"{OUT}/{nombre}.pdf"): shutil.copy(f"{OUT}/{nombre}.pdf", f"{B}/informe/{destino}"); print("listo:", destino)

# =====================================================================================
# 1. GUÍA DEL PROYECTO (todo lo que hicimos, explicado)
# =====================================================================================
g = Doc()
g.w(preambulo(), portada("Guía del proyecto: todo lo que hicimos y cómo funciona", "Documento interno del grupo"), r"\tableofcontents")

g.w(r"\chapter*{Cómo leer esta guía}\addcontentsline{toc}{chapter}{CÓMO LEER ESTA GUÍA}")
g.p("Esta guía explica, en palabras simples, todo lo que construimos para el Proyecto Integrador de Elite Retail UK: de dónde salen los datos, qué hace cada programa, "
    "qué significa cada gráfico y cada pantalla, qué normas seguimos y por qué. Cada vez que aparece una palabra técnica, se explica en el momento y además está en el glosario (capítulo 2).")
g.caja("Idea central en una frase: la empresa tenía muchos datos de ventas pero no podía usarlos para decidir. Construimos un sistema que los junta, los limpia, "
       "los analiza y le muestra a cada persona solo lo que necesita para decidir; y después mide si la decisión funcionó.")

# ---------- 1 ----------
g.cap(0, "El proyecto en simple")
g.cap(1, "La empresa")
g.p(f"Elite Retail UK es una cadena de tiendas del Reino Unido: 20 tiendas, 2.000 productos en 10 categorías, 100 proveedores, 500 empleados y unos 100.000 clientes. "
    f"En 2025 hizo 1.000.000 de ventas por £ {f(K['ventas'])} (libras esterlinas).")
g.cap(1, "Qué nos dio el docente")
g.items(["La plantilla del Proyecto Integrador (6 fases que debe tener el trabajo).",
         "Un script de base de datos (DW_Elite_Retail_Destino.sql) con el diseño de un «almacén de datos» vacío.",
         "El dataset oficial del caso (Kaggle): 1 millón de ventas reales del 2025 de la empresa, ya generadas."])
g.cap(1, "El problema que encontramos")
g.p(f"1) El almacén de datos estaba diseñado pero vacío: nadie había programado cómo llenarlo. 2) Los datos de ventas tienen errores: el {c(Q['ventas_con_algun_problema_pct'])} % de las ventas tiene "
    f"al menos un problema (por ejemplo, el {c(PB['Empleado de otra tienda registró la venta']['pct'])} % la registró un empleado de otra tienda). Sin datos confiables, la gerencia no puede medir nada.")
g.cap(1, "Lo que construimos")
g.tabla(["Pieza", "Para qué sirve"], [
    ("Carga de datos (ETL)", "cada noche copia las ventas nuevas al almacén de datos, revisa errores y deja registro"),
    ("Almacén de datos (Data Warehouse)", "base de datos ordenada para analizar, con el diseño del docente + mejoras"),
    ("Análisis estadístico", "regresiones, segmentación de clientes, escenarios, optimización y matriz de decisión"),
    ("Modelos de IA", "pronóstico de ventas, riesgo de que un cliente se vaya y ventas raras (anomalías)"),
    ("Aplicación web por rol", "cada persona que decide (gerente, compras, administrador) ve solo lo suyo"),
    ("Registro de decisiones", "el gerente aprueba una decisión y el sistema mide si funcionó"),
    ("App para iPhone", "lo mismo que la web, hecha especialmente para el celular"),
    ("UMA", "asistente con IA: se le pregunta por chat o por voz y responde con los datos reales")], "lX", "Las piezas del sistema")

# ---------- 2 glosario ----------
g.cap(0, "Glosario: las palabras técnicas, explicadas")
g.defs([
    ("WebGL", "la forma en que el navegador dibuja en 3D usando la tarjeta gráfica (así se ve UMA en la web)."),
    ("Raymarching / SDF", "técnica 3D: por cada píxel se lanza un rayo y una fórmula de distancia dice dónde está la figura. La usamos para UMA."),
    ("TPS (sistema transaccional)", "el sistema que registra cada venta en el momento (como las cajas registradoras). Está hecho para guardar rápido, no para analizar."),
    ("Data Warehouse (DW, almacén de datos)", "una copia ordenada de los datos, pensada para analizar y comparar en el tiempo."),
    ("ETL", "Extraer (sacar los datos del TPS), Transformar (limpiar y revisar) y Cargar (guardarlos en el DW). Es el «camión» que lleva los datos de un lado al otro."),
    ("Modelo estrella", "forma de ordenar el DW: una tabla central de «hechos» (las ventas) rodeada de tablas de «dimensiones» (tiempo, tienda, producto, cliente...). Dibujado parece una estrella."),
    ("Hecho", "lo que se mide: cantidad vendida, precio, costo, margen."),
    ("Dimensión", "desde dónde se mira el hecho: por mes, por tienda, por producto, por cliente."),
    ("KPI (indicador clave)", "un número que resume si algo va bien o mal, por ejemplo «ventas del mes» o «margen %»."),
    ("Margen bruto", "lo que queda de cada venta después de pagar el costo del producto: (precio − costo) / precio."),
    ("Ticket promedio", "cuánto gasta en promedio cada compra: ventas / número de compras."),
    ("Regresión", "técnica estadística que mide si una cosa (por ejemplo el tamaño de la tienda) explica otra (las ventas)."),
    ("R² (R cuadrado)", "de 0 a 1: qué parte de los cambios se explica con el modelo. 0,73 = explica el 73 %."),
    ("p (valor p)", "qué tan probable es que el resultado sea casualidad. Si p < 0,05 decimos que la relación es real («significativa»)."),
    ("Elasticidad (β)", "cuánto cambian las ventas si cambia el precio un 1 %. Cerca de 0 = el precio casi no influye."),
    ("RFM", "segmentar clientes por Recencia (hace cuánto compró), Frecuencia (cuántas veces) y Monto (cuánto gastó)."),
    ("CLV", "valor de vida del cliente: cuánto dinero deja un cliente durante todo el tiempo que compra."),
    ("Pareto (80/20)", "comprobar si pocos productos o clientes hacen la mayoría de las ventas."),
    ("Programación lineal", "método matemático para repartir un presupuesto de la mejor forma posible respetando reglas (como Solver de Excel)."),
    ("Matriz multicriterio", "tabla que puntúa cada alternativa según varios criterios con pesos (aquí: 50 % rentabilidad, 25 % riesgo, 25 % facilidad)."),
    ("ROI", "retorno de la inversión: cuánto se gana por cada libra invertida."),
    ("API", "la «ventanilla» del servidor: la web y el iPhone le piden datos por internet y el servidor responde en formato JSON."),
    ("JSON", "formato de texto para enviar datos entre programas."),
    ("Rol", "tipo de usuario (gerente, compras, administrador). Cada rol tiene permisos distintos. Solo hay roles que deciden: vender o contar inventario se hace en el TPS de la tienda."),
    ("HTTPS", "conexión cifrada: nadie en la red puede leer lo que se envía."),
    ("CSRF", "ataque donde otra página intenta hacer acciones en tu nombre. Lo bloqueamos con un código secreto (token) en cada escritura."),
    ("CSP", "regla del navegador que solo deja ejecutar el código de nuestra app, nada inyectado desde afuera."),
    ("Hash de contraseña", "las contraseñas se guardan transformadas de forma irreversible: ni nosotros podemos leerlas."),
    ("Mínimo privilegio", "cada programa tiene solo los permisos que necesita. La app no puede borrar tablas ni ver datos personales."),
    ("Docker", "programa que empaqueta cada parte (base de datos, app, servidor web) en «contenedores» que funcionan igual en cualquier computadora."),
    ("Caddy", "servidor web que pone el HTTPS delante de nuestra app."),
    ("Cron", "programador de tareas: ejecuta la carga de datos todas las noches a las 02:00."),
    ("Idempotente", "que se puede repetir sin efectos dobles: si la carga corre dos veces, no duplica ventas."),
    ("Bitácora (log)", "registro de cada carga: cuándo empezó, cuándo terminó, si salió bien y cuántas filas cargó."),
    ("LLM", "modelo de lenguaje (como Gemini o ChatGPT): entiende preguntas escritas o habladas."),
    ("Herramientas (tool-calling)", "funciones del servidor que el LLM puede usar para traer datos reales en vez de inventarlos."),
    ("Ollama", "programa para correr un LLM en la propia computadora, sin internet."),
    ("AUC", "nota de 0,5 a 1 de un modelo que clasifica: 0,5 = adivina al azar, 1 = perfecto."),
    ("Isolation Forest", "modelo de IA que encuentra datos «raros» que no se parecen al resto."),
    ("Gradient Boosting", "modelo de IA que combina muchos árboles de decisión pequeños para predecir."),
    ("SwiftUI", "el lenguaje y herramientas de Apple para hacer apps de iPhone."),
    ("UML", "lenguaje de diagramas estándar para dibujar sistemas (casos de uso, secuencia, clases...)."),
    ("WCAG", "norma de accesibilidad: que la app la puedan usar personas con discapacidad (contraste, teclado, lector de pantalla)."),
    ("RTO / RPO", "RTO = en cuánto tiempo volvemos a funcionar tras una falla (4 h). RPO = cuántos datos podemos perder como máximo (24 h)."),
])

# ---------- 3 datos ----------
g.cap(0, "De dónde salen los datos")
g.p("No tenemos cajas registradoras reales. El dataset del docente simula lo que las cajas habrían registrado durante 2025. Lo cargamos en una base llamada TPS_Elite_Retail, "
    "que hace de «sistema de ventas» de la empresa. A partir de ahí, todo funciona como en una empresa de verdad:")
g.items(["Cajas (fuera del proyecto) → registran cada venta en el TPS.", "Cada noche a las 02:00 el cron ejecuta el ETL.",
         "El ETL copia solo las ventas nuevas al Data Warehouse, revisa errores y anota todo en la bitácora.",
         "La web, el iPhone y UMA leen del Data Warehouse.",
         "Lo único que se escribe desde la app: las decisiones del gerente (aprobar, cambiar estado y medir). Ventas, conteos y devoluciones los registra el TPS de la tienda y la próxima carga los lleva al DW."], "enumerate")
g.fig("diag_arquitectura.png", "Arquitectura: TPS → ETL → Data Warehouse → aplicación → decisión", 0.95)
g.caja("Si en la defensa preguntan «¿y dónde está el sistema de ventas?»: el TPS es la base TPS_Elite_Retail, cargada con el dataset oficial. "
       "En una empresa real, las cajas escribirían ahí; nuestro sistema empieza desde ese punto.")

# ---------- 4 base de datos ----------
g.cap(0, "La base de datos")
g.cap(1, "Dos bases: TPS y Data Warehouse")
g.tabla(["Base", "Qué guarda", "Quién escribe"], [("TPS_Elite_Retail", "las ventas como las registraría la caja, más conteos, devoluciones y decisiones", "la carga inicial, el TPS de la tienda y la app (solo decisiones)"),
        ("DW_Elite_Retail_Destino", "las ventas ordenadas en modelo estrella, listas para analizar", "solo el ETL")], "llX")
g.cap(1, "El modelo estrella")
g.fig("diag_estrella.png", "Modelo estrella: la venta en el centro y las dimensiones alrededor", 0.8)
g.p("Respetamos íntegro el diseño del docente y le agregamos (sql/02_mejoras_propuestas.sql): fecha diaria, inventario, devoluciones, metas, bitácora del ETL, tabla de rechazos y vistas sin datos personales.")
g.cap(1, "Los scripts SQL")
g.tabla(["Archivo", "Qué hace"], [("01_DW_Elite_Retail_Destino_original.sql", "diseño original del docente, sin cambios"), ("02_mejoras_propuestas.sql", "las tablas y vistas que agregamos"),
        ("03_usuario_app.sql", "usuarios de la base con mínimo privilegio (app_elite y etl_elite)"), ("04_decisiones.sql", "tablas del registro de decisiones con su historial")], "lX")

# ---------- 5 ETL ----------
g.cap(0, "La carga de datos (ETL)")
g.p("Programa: etl/etl_elite_retail.py. Se ejecuta solo cada noche (etl/crontab.txt) o con el botón «Ejecutar carga ahora» del administrador.")
g.items(["Extrae solo las ventas nuevas (compara el número de transacción): por eso es incremental.",
         "Rechaza las filas imposibles (cantidad 0 o negativa, producto o tienda inexistente) y las guarda en etl_rechazos con el motivo.",
         "Marca como ADVERTENCIA las filas sospechosas pero posibles (por ejemplo, empleado de otra tienda): se cargan igual para no perder ventas, pero quedan señaladas.",
         "Anota cada carga en etl_bitacora: inicio, fin, estado OK/ERROR y filas.",
         "Resultado real: 1.000.000 de ventas cargadas en unos 33 segundos, 0 rechazadas, 1,2 millones de advertencias. Si corre otra vez: 0 filas nuevas (no duplica)."])
g.cap(1, "Los problemas de calidad que encontró")
g.tabla(["Problema", "Tabla", "%"], [(x["motivo"], x["tabla"], f"{c(x['pct'])} %") for x in Q["problemas"] if x.get("pct") is not None], "Xlr", "Alertas de calidad")
g.fig("05_calidad.png", "Gráfico de calidad: porcentaje de registros con cada problema", 0.75)
g.p("Cómo leer el gráfico: cada barra es un tipo de error y su largo es el porcentaje de registros afectados. La barra más larga (empleado de otra tienda, 95 %) muestra que no se puede saber qué vendedor vendió qué.")

# ---------- 6 análisis ----------
g.cap(0, "El análisis y qué significa cada gráfico")
g.p("Programa: analisis/analisis.py. Lee el DW y guarda todos los resultados en analisis/resultados.json y los gráficos en analisis/graficos/.")
g.cap(1, "Ventas mensuales")
g.fig("01_ventas_mensuales.png", "Ventas de cada mes de 2025", 0.8)
g.p(f"Cada barra es un mes. Son casi iguales: varían solo {c(R['variacion_mensual_cv_pct'])} % y el segundo semestre creció {c(K['crecimiento_pct'])} %. En una tienda real esperaríamos picos (Navidad). Conclusión: ventas muy estables (dataset sintético).")
g.cap(1, "Ventas por metro cuadrado de cada tienda")
g.fig("02_tiendas_m2.png", "Venta por m² de cada tienda", 0.8)
g.p(f"Cuánto vende cada tienda por cada m² de espacio. Va de £ {f(T['ventas_m2_min']['ventas_m2'])} a £ {f(T['ventas_m2_max']['ventas_m2'])}: las tiendas grandes desaprovechan espacio.")
g.cap(1, "Categorías")
g.fig("03_categorias.png", "Ventas y margen por categoría", 0.8)
g.p("Compara las 10 categorías de productos. Sirve a Compras para decidir dónde poner el presupuesto de promoción.")
g.cap(1, "Tamaño de la tienda contra sus ventas (regresión 1)")
g.fig("04_tamano_vs_ventas.png", "Cada punto es una tienda: tamaño (m²) contra ventas", 0.7)
g.p(f"Si las tiendas grandes vendieran más, los puntos subirían hacia la derecha. No pasa: la línea es casi plana. La regresión lo confirma: p = {c(RT['p_m2'])} (mayor que 0,05), así que el tamaño no explica las ventas. "
    f"El R² de {c(RT['r2'])} viene solo del mes. Decisión: no agrandar tiendas; revisar las grandes con poca venta por m².")
g.cap(1, "Precio contra unidades (regresión 2)")
g.p(f"Por producto, ¿se vende menos si es más caro? Elasticidad {c(RP['elasticidad'])} con p = {c(RP['p'])}: el precio casi no cambia cuánto se vende. Decisión: probar precios en pocas tiendas antes de cambiarlos.")
g.cap(1, "Ventas por día (regresión 3)")
g.p(f"¿Hay días de la semana que venden más? R² = {c(RD['r2'])} y p = {c(RD['p_modelo'])}: no. Decisión: personal parejo toda la semana.")
g.cap(1, "Segmentos de clientes (RFM)")
g.fig("06_rfm.png", "Porcentaje de ventas de cada grupo de clientes", 0.7)
g.tabla(["Grupo", "Clientes", "% ventas", "Qué hacer"], [(s["segmento"], f(s["clientes"]), f"{c(s['pct_ventas'])} %", {"Campeones": "VIP y preventas",
        "En riesgo (eran buenos)": "llamada + descuento", "Necesitan atención": "correo con novedades", "Nuevos / prometedores": "incentivo a la 2.ª compra", "Perdidos": "campaña masiva barata"}.get(s["segmento"], "")) for s in R["segmentos"]], "lrrX")
g.cap(1, "Matriz de alternativas")
g.fig("07_alternativas.png", "Prioridad de cada alternativa de decisión", 0.8)
g.p(f"Cada barra es una decisión posible con su puntaje (1 a 5). Gana «{AL['tabla'][0]['alternativa']}» porque es rentable, de bajo riesgo, fácil, y arregla la causa raíz: sin datos confiables no se puede medir ninguna otra decisión.")
g.cap(1, "Escenario y optimización")
g.p(f"Escenario: si los 3 proveedores principales suben 10 % su costo, el margen cae poco porque las compras están muy repartidas ({R['proveedores']['n']} proveedores en {R['proveedores']['paises']} países). "
    f"Optimización: repartir £ {f(O['presupuesto'])} de promoción entre categorías con programación lineal da £ {f(O['margen_neto_optimo'])} de margen neto, frente a £ {f(O['margen_neto_uniforme'])} repartiendo igual.")
g.cap(1, "Diagrama de Ishikawa")
g.fig("diag_ishikawa.png", "Causa-efecto: por qué la empresa no puede decidir con datos", 0.95)
g.p("Se lee de derecha a izquierda: el problema está en la «cabeza» del pescado y cada espina es un tipo de causa (datos, tecnología, procesos, gestión, legal, personas).")

# ---------- 7 IA ----------
g.cap(0, "Los modelos de inteligencia artificial")
g.p("Programa: analisis/ia_entrenar.py → analisis/ia_resultados.json. Los entrenamos nosotros con scikit-learn (librería de Python).")
pr, rg, an = IA["pronostico"], IA["riesgo"], IA["anomalias"]
g.defs([("Pronóstico de ventas", f"{pr['metodo']}. Error {c(pr['error_modelo_pct'])} % frente a {c(pr['error_ingenuo_pct'])} % de repetir el último mes. Sirve para planificar compras y personal."),
        ("Riesgo de abandono", f"{rg['modelo']}. Con clientes reales logra AUC {c(rg['auc_uci'])} (bueno). Con los datos de Elite da AUC {c(rg['auc_aplicado_a_elite'])} (azar), porque el dataset es sintético: por eso en la app aparece como EXPERIMENTAL. Esto también es un hallazgo honesto."),
        ("Anomalías", f"{an['modelo']}. Revisó {f(an['lineas_revisadas'])} líneas y marcó {f(an['anomalas'])} como raras (£ {f(an['importe_anomalo'])}). Sirve para auditar ventas sospechosas.")])

# ---------- 8 app web ----------
g.cap(0, "La aplicación web, pantalla por pantalla")
g.p("Programa: app/servidor.py (Flask, Python) y la interfaz en app/static (HTML, CSS y JavaScript). Se entra con usuario y contraseña; según el rol se ven pestañas distintas.")
g.tabla(["Rol", "Nivel", "Pestañas", "Qué decide"], [("Compras", "táctico", "Proveedores, Precios", "a quién comprar, qué promocionar"),
        ("Gerente", "estratégico", "Resumen, Clientes, Decisiones, Análisis, Calidad de datos", "en qué invertir y si funcionó"),
        ("Administrador", "técnico", "Estado del sistema", "si la carga funcionó y relanzarla")], "llXX", "Qué ve cada rol")
for img, t, txt in [
    ("web_resumen.jpg", "Resumen", "La tarjeta naranja es la cifra principal (ventas del año) con una mini curva de los meses. Al lado: margen, clientes y ticket. El gráfico de barras compara cada mes con la meta (línea punteada). A la derecha, las decisiones prioritarias."),
    ("web_clientes.jpg", "Clientes", "Clientes que vuelven, valor de un cliente (CLV), gasto anual y frecuencia. La dona muestra qué parte de las ventas hace cada grupo RFM y la lista dice qué hacer con cada uno."),
    ("web_decisiones.jpg", "Decisiones", "Arriba: cuántas decisiones están en seguimiento, por decidir y cerradas. Los 4 pasos explican el flujo. Cada decisión muestra el indicador, la meta, el avance y los botones según su estado."),
    ("web_analisis.jpg", "Análisis", "Las regresiones contadas como preguntas: ¿tiendas grandes venden más? No. ¿El precio cambia las ventas? Casi no. ¿Hay días de más venta? No. Debajo, la venta por m² de cada tienda."),
    ("web_calidad.jpg", "Calidad de datos", "Porcentaje de ventas con alguna alerta, tipos de alerta y ventas descartadas (0: ninguna se pierde). Cada barra es un problema y su porcentaje.")]:
    g.cap(1, t); g.fig(img, f"Pantalla {t} (gerente)", 0.88); g.p(txt)
g.cap(1, "Detalles de diseño")
g.items(["Cada pantalla dice de cuándo son los datos («Datos al 5 dic 2026, 19:18»).", "Números con coma decimal y fechas legibles.",
         "Lo técnico (R², p, tablas) queda plegado en «Detalle técnico».", "Modo oscuro automático si el equipo lo usa.",
         "Accesible (WCAG 2.1 AA): se usa con teclado, con lector de pantalla y con buen contraste.", "Si una pantalla falla, aparece «Reintentar»."])

# ---------- 9 decisiones ----------
g.cap(0, "El registro de decisiones")
g.p("Es lo que convierte el tablero en un sistema de soporte a decisiones completo: analizar → decidir → ejecutar → medir.")
g.items(["Paso 1 · Elegir: el gerente ve las alternativas ordenadas por prioridad.",
         "Paso 2 · Aprobar: asigna responsable, fecha límite, indicador (ventas del mes, margen % o ticket) y meta. El sistema guarda el valor inicial.",
         "Paso 3 · Medir: el avance se calcula solo con el DW o se ingresa una medición manual.",
         "Paso 4 · Cerrar: Terminar (Hecha) o Descartar con motivo. Todo queda en el historial."], "enumerate")
g.w(r"\[ \text{avance} = \frac{\text{valor actual} - \text{valor inicial}}{\text{meta} - \text{valor inicial}} \times 100 \]")
g.p("Ejemplo: margen inicial 74,8 %, meta 76 %, actual 75,4 % → avance = (75,4 − 74,8) / (76 − 74,8) = 50 %. Si el indicador empeora, el avance es negativo y la app dice «Empeoró».")

# ---------- 10 iPhone ----------
g.cap(0, "La app para iPhone")
g.p("Carpeta ios/. Hecha en SwiftUI (nativa, no es la web metida en el teléfono). Nombre visible: «Elite Retail»; UMA es la asistente que vive dentro.")
g.w(r"\begin{figure}[H]\centering\includegraphics[width=0.24\linewidth]{ios_resumen.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_decisiones.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_analisis.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_calidad.jpg}\caption{App iPhone: Resumen, Decisiones, Análisis y Calidad}\end{figure}")
g.items(["Mismas pestañas por rol que la web, con gráficos de Swift Charts.", "Botón «Exportar a Excel»: genera un archivo CSV con todas las tablas de la pestaña.",
         "UMA en 3D flota abajo a la derecha: tócala y se abre el chat.", "Al abrir busca sola el servidor (Wi-Fi o hotspot del iPhone) en 3 segundos.", "Contraseña guardada en el Llavero de iOS (seguro).",
         "Conexión HTTPS que solo confía en el certificado de nuestro servidor (pinning).", "Siri: «Pregúntale a UMA en Elite Retail».",
         "Decisiones pide confirmación antes de cambiar el estado y un motivo al descartar."])

# ---------- 11 UMA ----------
g.cap(0, "UMA, la asistente con IA")
g.p("Programa: app/uma.py. UMA entiende preguntas escritas o habladas («¿cuánto vendí este mes?») y responde con los datos reales.")
g.items(["Usa un LLM: Gemini por internet; si no hay internet, un modelo local con Ollama.",
         "No inventa números: llama a «herramientas» del servidor que consultan el DW.",
         "Cada rol solo puede usar sus herramientas (compras no puede preguntar por los clientes en riesgo del gerente).",
         "Límite de 20 preguntas por minuto para evitar abusos.", "Habla en voz alta y tiene avatar 3D que reacciona (escucha, piensa, habla)."])
g.cap(1, "Cómo hicimos a UMA en 3D")
g.defs([("Web: WebGL + raymarching", "el navegador dibuja en 3D con la tarjeta gráfica. Por cada píxel se lanza un rayo que avanza a saltos; una fórmula (SDF) dice qué tan lejos está la cabeza, el visor, los ojos o el aro. Cuando llega a casi cero, pinta ese punto con luz y brillo. No usamos librerías de afuera."),
        ("iPhone: SceneKit", "el motor 3D de Apple. UMA está armada con piezas (esferas, cápsulas, cilindros y un toroide) con materiales que reflejan la luz como objetos reales (PBR)."),
        ("Animación por estados", "lista: mira a los lados; escucha: late; piensa: mueve la cabeza; habla: mueve la boca. Siempre parpadea."),
        ("Respaldo", "si la computadora no puede dibujar 3D, sale la cara plana de antes, así nunca se rompe.")])

# ---------- 12 seguridad ----------
g.cap(0, "Seguridad")
g.tabla(["Medida", "Qué evita"], [("Login con contraseña con hash y límite de 5 intentos", "que adivinen contraseñas"), ("Roles sin herencia", "que alguien vea lo que no le corresponde"),
        ("Usuario de base de mínimo privilegio", "que un error o ataque borre tablas o lea datos personales"), ("HTTPS con Caddy", "que lean los datos en la red"),
        ("Token CSRF", "que otra página haga acciones en tu nombre"), ("CSP estricta y escape de HTML", "que inyecten código (XSS)"),
        ("Validación de entradas", "datos imposibles (negativos, fechas falsas, infinito)"), ("Secretos en .env, fuera de Git", "que se filtren contraseñas y claves")], "lX", "Medidas de seguridad")
g.p("Referencias: OWASP ASVS nivel 1 (lista de controles de seguridad web) e ISO/IEC 25010 (calidad del software).")

# ---------- 13 normas ----------
g.cap(0, "La teoría: ¿qué es un DSS?")
g.p("Un DSS (sistema de soporte a decisiones) ayuda a una persona a decidir cuando el problema no tiene una receta fija (semiestructurado). No decide solo: da datos, alternativas y una recomendación. Estas son las tres ideas que el profe puede preguntar:")
g.defs([("Gorry y Scott Morton", "ordenan las decisiones por nivel (operativo, táctico, estratégico) y por estructura. El DSS sirve en las semiestructuradas de los niveles táctico y estratégico. Por eso solo tenemos gerente, compras y admin: vender o contar inventario es operativo y lo hace el TPS."),
        ("Simon: las fases de una decisión", "inteligencia (ver el problema: Fases 1 y 2), diseño (crear alternativas: Fases 3 y 4), elección (escoger: Fase 5) e implementación (aplicar y medir: Fase 6 y el registro de decisiones)."),
        ("Sprague: las partes de un DSS", "base de datos (nuestro Data Warehouse), base de modelos (regresiones, matriz, optimización, IA) e interfaz (web, iPhone, UMA). Hoy se suma una base de conocimiento: UMA."),
        ("Tipo de DSS (Power)", "el nuestro es orientado a datos y a modelos, con una parte orientada al conocimiento (UMA).")])
g.w(TIKZ.replace("CAPT", "Las partes de un DSS en nuestro proyecto"))

g.cap(0, "Metodologías y normas que usamos")
g.defs([("Kimball", "método para construir el Data Warehouse en modelo estrella, paso a paso."), ("CRISP-DM", "6 pasos para proyectos de análisis de datos: negocio, datos, preparación, modelado, evaluación y despliegue."),
        ("Scrum", "forma de organizar el trabajo en sprints (bloques de 2 semanas) con una lista priorizada de tareas."), ("UML 2.5", "diagramas estándar del sistema."),
        ("ISO/IEC/IEEE 29148", "cómo escribir los requisitos del software (tabla de requisitos en la Fase 1); es la norma que reemplazó a la IEEE 830."), ("ISO 22301", "plan de continuidad: qué hacer si algo falla (Anexo B del informe)."),
        ("OWASP ASVS", "controles de seguridad para aplicaciones web."), ("WCAG 2.1 AA", "accesibilidad."), ("ISO/IEC 25010", "características de calidad del software (seguridad, usabilidad, mantenibilidad...).")])

# ---------- 14 diagramas ----------
g.cap(0, "Los diagramas UML: qué muestra cada uno")
g.tabla(["Diagrama", "Qué muestra"], [("Casos de uso", "qué puede hacer cada actor (gerente, compras, administrador) con el sistema"),
        ("Secuencia", "el orden de los mensajes entre partes, por ejemplo al iniciar sesión"), ("Actividad", "el flujo de trabajo de la tienda a la decisión"),
        ("Clases del DW", "las tablas del modelo estrella y cómo se relacionan"),
        ("Despliegue", "en qué máquina corre cada parte (Docker en la Mac)"), ("Paquetes", "cómo se agrupa el código en 4 capas"),
        ("Diagramas de máquina de estados", "los estados de una carga, una venta o una sesión"), ("C4 (niveles 1 a 3)", "el sistema visto de lejos a cerca: contexto, contenedores y componentes")], "lX")
g.fig("uml_casos_uso.png", "Ejemplo: diagrama de casos de uso", 0.85)

# ---------- 15 calidad ----------
g.cap(0, "Pruebas, revisiones y cómo se ejecuta")
g.cap(1, "Pruebas automáticas")
g.p("Carpeta tests/: 32 pruebas que se corren con pytest. Prueban la seguridad, la API, los tableros, el contrato de la API (OpenAPI), el asistente UMA y la carga de datos con SQL Server.")
g.cap(1, "Revisión externa con Codex")
g.p("Pedimos a otra IA (Codex) que revise el trabajo como revisor independiente en tres enfoques. Notas iniciales: técnica 6,5/10, diseño 6,5/10, experiencia de usuario 5,5/10. "
    "Corregimos lo grave: permisos por rol, modelo de abandono rotulado como experimental, decisiones medibles y auditadas, validación en el iPhone, lenguaje de negocio, fecha de los datos y botones más claros.")
g.cap(1, "Cómo encenderlo")
g.items(["Abrir Docker Desktop.", "En la carpeta del proyecto: docker compose up -d (base de datos, app y Caddy).", "Abrir https://localhost (o la IP de la Mac desde el celular en la misma Wi-Fi).",
         "Usuarios de prueba: gerente, compras, admin (contraseñas en .env; no se comparten por chat).", "iPhone: abrir la app Elite Retail."], "enumerate")

# ---------- 16 carpetas ----------
g.cap(0, "Mapa de carpetas")
g.tabla(["Carpeta", "Contenido"], [("sql/", "scripts de la base de datos"), ("datos/", "carga del dataset y preparación de la base"), ("etl/", "carga nocturna y cron"),
        ("analisis/", "análisis, gráficos y modelos de IA"), ("app/", "servidor web, seguridad, UMA y la interfaz"), ("ios/", "app de iPhone"), ("tests/", "pruebas automáticas"),
        ("docs/", "API (openapi.yaml) y diagramas"), ("informe/", "informe, presentación, guías y generadores de documentos")], "lX")

g.guardar("guia_proyecto", "Guia_del_Proyecto.pdf")

# =====================================================================================
# 2. GUÍA DE DEFENSA
# =====================================================================================
d = Doc()
d.w(preambulo(), portada("Guía de defensa", "Guion, demostración y preguntas probables"), r"\tableofcontents")
d.cap(0, "Regla de oro para responder")
d.caja("Evidencia (un dato o un archivo) → problema → solución → cómo se mide. Si no sabes algo: «eso lo dejamos como trabajo futuro y lo mediríamos así...».")

d.cap(0, "Guion de exposición por integrante")
n1, n2, n3 = (x[0] for x in INTEGRANTES)
d.tabla(["Integrante", "Parte", "Tiempo"], [(n1, "Caso, problema y solución técnica (ETL, DW, app, decisiones, iPhone, UMA)", "4 min"),
        (n2, "Datos y análisis estadístico (calidad, regresiones, RFM)", "3 min"), (n3, "Finanzas, optimización, matriz de decisión y recomendaciones", "3 min")], "lXr")
d.cap(1, f"{n1}: caso, problema y solución")
d.items([f"Caso: Elite Retail UK, 20 tiendas, 2.000 productos, 100 mil clientes, 1 millón de ventas en 2025 (£ {f(K['ventas'])}).",
         f"Problema: el DW del docente estaba vacío y el TPS acepta datos malos: {c(Q['ventas_con_algun_problema_pct'])} % de ventas con alguna alerta.",
         "Solución: ETL nocturno con control de calidad → DW mejorado → app por rol en web e iPhone → registro de decisiones que mide el resultado → UMA para preguntar en lenguaje natural."])
d.cap(1, f"{n2}: datos y análisis")
d.items([f"Calidad: {c(PB['Empleado de otra tienda registró la venta']['pct'])} % de ventas registradas por empleados de otra tienda; productos inactivos vendidos; emails repetidos.",
         f"Regresión 1: el tamaño de la tienda no explica las ventas (p = {c(RT['p_m2'])}).", f"Regresión 2: el precio casi no cambia lo vendido (elasticidad {c(RP['elasticidad'])}).",
         f"RFM: {f(seg['En riesgo (eran buenos)']['clientes'])} clientes «en riesgo» que eran buenos."])
d.cap(1, f"{n3}: finanzas y decisión")
d.items([f"Margen bruto {c(K['margen_pct'])} %, CLV £ {f(FM['clv'])}.", f"Optimización: £ {f(O['margen_neto_optimo'])} vs £ {f(O['margen_neto_uniforme'])} repartiendo igual.",
         f"Matriz: gana «{AL['tabla'][0]['alternativa']}» (prioridad {c(AL['tabla'][0]['puntaje'])} de 5).", "Recomendación: piloto de 3 meses medido con el registro de decisiones."])

d.cap(0, "Demostración paso a paso")
d.items(["Antes: Docker Desktop abierto, https://localhost cargado, iPhone desbloqueado con la app abierta.",
         "Gerente → Resumen: «esta es la cifra principal; aquí la fecha de los datos».", "Gerente → Calidad: «el 96,2 % tiene alguna alerta, pero ninguna venta se pierde».",
         "Gerente → Decisiones: aprobar una opción (responsable, fecha, indicador, meta) → Iniciar → Medir → Historial.",
         "Compras → Proveedores y Precios: a quién comprar y qué promocionar.", "Administrador → Ejecutar carga y mostrar la bitácora (0 filas nuevas = no duplica).",
         "iPhone: mostrar las mismas pestañas, exportar a Excel y preguntarle a UMA «¿cómo van las ventas?»."], "enumerate")
d.cap(1, "Si algo falla en vivo")
d.items(["La web no carga: revisar que Docker esté encendido; usar las capturas del informe.", "UMA no responde: sin internet usa el modelo local; si tampoco, explicar con las capturas.",
         "El iPhone no conecta: debe estar en la misma Wi-Fi o en su hotspot (la app busca sola el servidor); si no, mostrar la web en el celular como respaldo."])

d.cap(0, "Números que hay que saber")
d.tabla(["Dato", "Valor"], [("Ventas 2025", f"£ {f(K['ventas'])}"), ("Ventas (transacciones)", "1.000.000"), ("Clientes", f(K["clientes"])), ("Margen bruto", f"{c(K['margen_pct'])} %"),
        ("Ticket promedio", f"£ {f(K['ticket_promedio'])}"), ("Ventas con alguna alerta", f"{c(Q['ventas_con_algun_problema_pct'])} %"), ("Tiempo de la carga", "≈ 33 s"),
        ("Tamaño tienda: p", c(RT["p_m2"])), ("Elasticidad precio", c(RP["elasticidad"])), ("Clientes en riesgo", f(seg["En riesgo (eran buenos)"]["clientes"])),
        ("CLV", f"£ {f(FM['clv'])}"), ("Pronóstico: error", f"{c(IA['pronostico']['error_modelo_pct'])} % (vs {c(IA['pronostico']['error_ingenuo_pct'])} %)"),
        ("Pruebas automáticas", "32"), ("RTO / RPO", "4 h / 24 h")], "Xr", "Números clave")

d.cap(0, "Preguntas probables")
qa = [("¿De dónde salen los datos si no hay cajas?", "Del dataset oficial del caso cargado en la base TPS_Elite_Retail, que hace de sistema de ventas. En una empresa real las cajas escribirían ahí; nuestro sistema empieza en ese punto."),
      ("¿Qué diferencia hay entre TPS y DW?", "El TPS registra cada venta al momento; el DW guarda los datos ordenados e históricos para analizar."),
      ("¿Qué es el ETL y qué está automatizado?", "Extrae, limpia y carga. Corre solo cada noche, carga solo lo nuevo, marca problemas y deja bitácora."),
      ("¿Por qué no rechazan las ventas con advertencia?", "Porque son ventas reales: rechazarlas falsearía los totales. Se cargan marcadas y se reportan para corregir el origen."),
      ("¿Qué significa p = 0,4?", "Que la relación puede ser casualidad: el tamaño de la tienda no explica las ventas."),
      ("¿Por qué casi nada sale significativo?", "Porque todo rinde igual (dataset sintético). Eso mismo es un hallazgo: no hay gestión diferenciada."),
      ("¿Cómo sabe el sistema si una decisión funcionó?", "Al aprobarla guarda el valor inicial del indicador y la meta; luego mide el valor actual desde el DW y calcula el avance. Todo queda en el historial."),
      ("¿Qué decisiones toma el gerente con esto?", "Las 5 alternativas de la matriz: validar en caja, consolidar proveedores, reactivar clientes en riesgo, rediseñar fidelidad y cerrar/reducir la tienda con menor venta por m²."),
      ("¿Por qué gana validar en caja?", "Buena rentabilidad, bajo riesgo, fácil, y corrige la causa raíz: sin datos confiables no se puede medir ninguna otra decisión."),
      ("¿UMA puede inventar datos?", "No: responde usando funciones del servidor que leen el DW, y cada rol solo usa las suyas."),
      ("¿Por qué el modelo de abandono dice experimental?", "Con clientes reales tiene AUC 0,80, pero con el dataset sintético da 0,50 (azar). Lo decimos con honestidad en vez de esconderlo."),
      ("¿Cómo protegen los datos?", "HTTPS, contraseñas con hash, roles sin herencia, token CSRF, CSP estricta y un usuario de base que no puede ver datos personales."),
      ("¿Qué pasa si se cae el servidor?", "Plan ISO 22301: respaldo diario, restaurar, re-ejecutar el ETL (no duplica); volver en menos de 4 h perdiendo como máximo 24 h."),
      ("¿Por qué una app nativa y no solo la web?", "Para el gerente y compras en movimiento: notificaciones, Siri, Llavero y exportar a Excel desde el teléfono."),
      ("¿Qué normas siguieron?", "ISO/IEC/IEEE 29148, sucesora de IEEE 830 (requisitos), ISO 22301 (continuidad), OWASP ASVS (seguridad), WCAG 2.1 AA (accesibilidad), ISO/IEC 25010 (calidad), UML 2.5; métodos Kimball, CRISP-DM y Scrum."),
      ("¿Cómo hicieron a UMA en 3D?", "En la web con WebGL y raymarching: una fórmula de distancia por cada pieza (cabeza, visor, ojos, aro) que la tarjeta gráfica dibuja en tiempo real, sin librerías. En el iPhone con SceneKit, el motor 3D de Apple. Reacciona según escucha, piensa o habla."),
      ("¿Por qué esto es un DSS y no solo un tablero?", "Porque tiene las tres partes de Sprague (datos, modelos e interfaz) y recorre las fases de Simon: muestra el problema, crea alternativas, recomienda una y después mide si la decisión funcionó."),
      ("¿Por qué solo 3 roles?", "Porque un DSS apoya a quien decide (niveles táctico y estratégico). El vendedor y el encargado hacen tareas operativas: registrar ventas o inventario es trabajo del TPS, no de un sistema de soporte a decisiones."),
      ("¿Limitaciones?", "Dataset sintético y muy uniforme; no trae metas ni el precio cobrado; los montos de la matriz son supuestos a validar con un piloto.")]
for q, a in qa:
    d.b(q); d.p(a)
d.guardar("guia_defensa", "Guia_Defensa.pdf")
