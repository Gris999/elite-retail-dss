"""Genera dos documentos con el mismo estilo del informe (estilo_latex.py):
  1. Guia_del_Proyecto.pdf  -> explica TODO lo que hicimos, en simple, para el grupo (cada técnica, cada gráfico, cada pantalla).
  2. Guia_Defensa.pdf       -> guion por diapositiva, demostración, números clave y preguntas probables.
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
# 1. GUÍA DE ESTUDIO (todo lo que hicimos, explicado en simple)
# =====================================================================================
CA = {a["alternativa"]: a for a in R["cartera"]["tabla"]}
g = Doc()
g.w(preambulo(), portada("Guía de estudio: el problema, la solución y todo lo que hicimos", "Documento interno del grupo"), r"\tableofcontents")

g.w(r"\chapter*{Cómo usar esta guía}\addcontentsline{toc}{chapter}{CÓMO USAR ESTA GUÍA}")
g.p("Esta guía es para estudiar antes de la defensa. Cuenta todo el proyecto en palabras simples: cuál era el problema, qué construimos, cómo se usa el sistema en la web y en el iPhone, "
    "qué hicimos con inteligencia artificial y cómo está armado el informe punto por punto. Cuando aparece una palabra técnica, se explica en ese momento; al final hay un glosario.")
g.caja("En una frase: Elite Retail tenía un millón de ventas registradas pero no podía usarlas para decidir. Hicimos un sistema que junta y limpia esos datos, los analiza, "
       "compara alternativas con dinero real y le muestra al gerente, en la web o en el iPhone, qué le conviene hacer.")

# ---------------------------------------------------------------- 1 PROBLEMA
g.cap(0, "El problema")
g.p(f"Elite Retail UK es una cadena de 20 tiendas en el Reino Unido. En 2025 vendió £ {f(K['ventas'])} en {f(K['transacciones'])} ventas, a {f(K['clientes'])} clientes, con un margen del {c(K['margen_pct'])} %. "
    "Tenía muchos datos, pero guardados en un sistema hecho para registrar ventas, no para analizarlas. Los gerentes decidían con planillas sueltas y sin saber si los números eran confiables.")
g.cap(1, "Lo que encontramos al revisar los datos")
g.tabla(["Hallazgo", "Qué significa"], [
    [f"{c(Q['ventas_con_algun_problema_pct'])} % de las ventas con algún error", "casi todas las ventas tienen algo raro: vendedor de otra tienda, venta antes del alta del cliente o producto inactivo"],
    [f"{c(PB['Empleado de otra tienda registró la venta']['pct'])} % vendidas por empleados de otra tienda", "el sistema no controla quién vende en cada tienda"],
    [f"{c(R['inactivos']['pct'])} % de la venta en productos inactivos", "se venden productos que figuran como dados de baja"],
    [f"{f(seg['En riesgo (eran buenos)']['clientes'])} clientes en riesgo", f"eran buenos clientes y dejaron de venir; valen el {c(seg['En riesgo (eran buenos)']['pct_ventas'])} % de la venta"],
    ["El tamaño de la tienda no explica la venta", "tener más metros cuadrados no hace vender más"],
], "lX")
g.p("La pregunta del proyecto fue: ¿cómo ayudamos a quien decide a usar estos datos para elegir bien en qué invertir, a qué clientes cuidar y qué corregir?")

# ---------------------------------------------------------------- 2 SOLUCIÓN
g.cap(0, "La solución: un DSS")
g.p("DSS significa Sistema de Soporte a la Toma de Decisiones. No decide solo: ordena los datos, prueba alternativas y le muestra a la persona cuál conviene y por qué. "
    "La decisión final la toma el gerente. Seguimos el modelo clásico de Sprague, que dice que un DSS tiene cuatro partes:")
g.w(TIKZ.replace("CAPT", "Las cuatro partes de nuestro DSS"))
g.defs([
    ("Base de datos", "un Data Warehouse (almacén de datos) con las ventas limpias, ordenadas para analizar rápido."),
    ("Base de modelos", "las fórmulas y programas que calculan: estadística, VAN y TIR, programación lineal, cartera óptima y los modelos de IA."),
    ("Base de conocimiento", "UMA, un asistente con IA que responde preguntas usando los datos reales."),
    ("Interfaz", "las pantallas: la web por rol, la app de iPhone y la voz."),
])
g.p("Solo lo usan quienes deciden: el gerente (decide), compras (proveedores y precios) y el administrador (que todo funcione). Los vendedores no lo usan porque no toman estas decisiones.")

# ---------------------------------------------------------------- 3 CÓMO FUNCIONA
g.cap(0, "Cómo funciona el sistema por dentro")
g.p("El recorrido de un dato es así: la venta se registra en el sistema de la tienda (TPS, sistema transaccional). Cada noche a las 02:00 un programa llamado ETL la copia, la revisa y la guarda limpia en el Data Warehouse. "
    "Después los análisis y modelos leen de ahí, y la web, el iPhone y UMA muestran los resultados.")
g.defs([
    ("ETL (Extraer, Transformar, Cargar)", f"programa que copia los datos, los revisa y los carga. Carga el millón de ventas en unos 33 segundos. Si se ejecuta dos veces no duplica nada. Los errores no se borran: se anotan ({f(1223572)} anotaciones) para que la empresa los corrija."),
    ("Data Warehouse en estrella", "una tabla central con las ventas (hechos) y alrededor tablas que la describen (cliente, producto, tienda, empleado, proveedor, fecha, método de pago). Parece una estrella; por eso el nombre."),
    ("Servidor", "un programa en Python (Flask) que entrega las pantallas y los datos. Todo corre en Docker, que empaqueta la base de datos, el servidor y el candado HTTPS para que se instale igual en cualquier computadora."),
    ("Base de datos", "SQL Server 2022. Hay dos bases: la de ventas original (TPS_Elite_Retail) y el almacén (DW_Elite_Retail_Destino)."),
])
g.cap(1, "Seguridad, en simple")
g.items(["Las contraseñas se guardan cifradas (no se pueden leer).",
         "Tras 5 intentos fallidos se bloquea el acceso un rato.",
         "Cada rol ve solo sus pantallas; el sistema lo revisa en el servidor, no solo en la pantalla.",
         "La conexión va por HTTPS (con candado), y la web tiene protecciones contra ataques comunes (CSRF y CSP).",
         "La web y el ETL usan usuarios de base de datos distintos, cada uno con el mínimo permiso que necesita."])

# ---------------------------------------------------------------- 4 WEB
g.cap(0, "Cómo se usa la web")
g.p("Se entra con usuario y contraseña. Según el rol, aparecen distintas pestañas:")
g.tabla(["Rol", "Pestañas", "Para qué sirven"], [
    ["Gerente", "Resumen", "ventas, margen, clientes y ticket del año, con la tendencia mensual"],
    ["", "Clientes", "grupos RFM, clientes en riesgo y su valor"],
    ["", "Decisiones", "alternativas con VAN y TIR; se aprueba una, se mide su avance y se cierra"],
    ["", "Análisis", "regresiones, escenarios y pronóstico"],
    ["", "Calidad", "errores de datos encontrados por el ETL"],
    ["Compras", "Proveedores y Precios", "concentración de proveedores, márgenes y efecto de subir o bajar precios"],
    ["Administrador", "Estado del sistema", "si la carga nocturna salió bien, cuántas filas, cuánto tardó"],
], "llX")
g.fig("web_resumen.jpg", "Pantalla Resumen del gerente", 0.85)
g.p("El registro de decisiones sigue tres pasos: aprobar → medir → cerrar. El avance se calcula así: avance = (valor actual − valor inicial) ÷ (meta − valor inicial) × 100. "
    "Por ejemplo, si había 20.679 clientes en riesgo, la meta es bajar a 18.000 y hoy hay 19.500, el avance es del 44 %.")
g.fig("web_decisiones.jpg", "Pantalla Decisiones: alternativas y seguimiento", 0.85)

# ---------------------------------------------------------------- 5 IPHONE
g.cap(0, "Cómo se usa la app de iPhone")
g.p("La app está hecha en SwiftUI, el lenguaje de Apple para pantallas. Lee los mismos datos del mismo servidor, así que muestra lo mismo que la web pero en el bolsillo.")
g.items(["Se conecta sola: busca el servidor en el Wi-Fi de casa o en el hotspot del celular, sin escribir direcciones.",
         "Gráficos con Swift Charts y botón para exportar a CSV (para abrir en Excel).",
         "Guarda la sesión en el Llavero del iPhone (Keychain) y verifica el certificado del servidor, para que nadie se haga pasar por él.",
         "Funciona con Siri y tiene a UMA en 3D flotando para preguntar con la voz."])
g.w(r"\begin{figure}[H]\centering\includegraphics[width=0.3\linewidth]{ios_resumen.jpg}\hspace{1cm}\includegraphics[width=0.3\linewidth]{ios_decisiones.jpg}\caption{App de iPhone: Resumen y Decisiones}\end{figure}")

# ---------------------------------------------------------------- 6 IA
g.cap(0, "Lo que hicimos con inteligencia artificial")
g.p("Usamos IA de dos formas distintas: dentro del sistema (para que el gerente tenga predicciones y un asistente) y como herramienta para construir el proyecto.")
g.cap(1, "IA dentro del sistema: tres modelos")
g.p("Los tres están en analisis/ia_entrenar.py, hechos con Python y la librería scikit-learn (la más usada para aprendizaje automático). Siempre con la misma semilla (42), para que den el mismo resultado si se vuelven a correr. "
    "Como el dataset oficial es sintético (inventado, sin patrones reales), usamos también un dataset real de un minorista del Reino Unido (UCI Online Retail II) para aprender comportamientos reales.")
P, CH, AN = IA.get("pronostico", {}), IA.get("abandono", IA.get("churn", {})), IA.get("anomalias", {})
g.tabla(["Modelo", "Qué hace", "Resultado", "Cómo leerlo"], [
    ["Pronóstico de ventas", "toma el nivel del último año y lo ajusta con la temporada aprendida del minorista real", "error 16,5 % (sin modelo: 24,5 %)", "predice enero a marzo de 2026, mejor que repetir el último mes"],
    ["Riesgo de abandono", "Gradient Boosting: muchos árboles de decisión pequeños que se corrigen entre sí, con datos RFM", "AUC 0,796 en datos reales; 0,5 en Elite", "EXPERIMENTAL: funciona con datos reales, pero en Elite no se puede confirmar porque los datos son inventados; marca 21.741 clientes"],
    ["Ventas raras", "Isolation Forest: aísla las ventas que se parecen poco a las demás", "4.991 de 1.000.000 líneas (£ 25,8 M)", "no dice que sean fraude: son las que conviene revisar a mano"],
], "p{2.4cm}p{4.2cm}p{3cm}X")
g.defs([("AUC", "nota de 0,5 a 1 que mide si el modelo separa bien a los que se van de los que se quedan. 0,5 es como tirar una moneda; 0,8 es bueno."),
        ("Error del pronóstico", "cuánto se equivoca en promedio, en porcentaje.")])
g.cap(1, "UMA: el asistente")
g.p("UMA es un agente construido sobre un modelo de lenguaje (LLM, el mismo tipo de tecnología de ChatGPT). Puede usar Gemini (de Google, por internet) u Ollama (un modelo que corre en la propia computadora, sin internet). "
    "Cuando el gerente pregunta algo, UMA no inventa: elige una herramienta, que es una consulta fija a la base de datos, y responde con ese dato.")
g.items(["Herramientas: resumen general, ventas por tienda, pronóstico, clientes en riesgo, ventas raras, compras y proveedores, y cómo funciona UMA.",
         "Cada rol solo puede usar sus herramientas (compras no ve clientes, por ejemplo).",
         "Límite de 20 preguntas por minuto para no abusar del servicio.",
         "Habla con voz y tiene un avatar en 3D (en la web con WebGL, en el iPhone con SceneKit)."])
g.cap(1, "IA para construir el proyecto")
g.p("Usamos dos asistentes de programación. La regla fue: la IA propone, nosotros revisamos y decidimos.")
g.defs([("Claude Code", "asistente de programación de Anthropic. Ayudó a escribir el ETL, los análisis, el servidor web, la app de iPhone y los programas que generan el informe, las guías y esta presentación."),
        ("Codex", "asistente de OpenAI. Lo usamos como revisor externo: calificó el sistema al principio (técnica 6,5, diseño 6,5, facilidad de uso 5,5) y con esa crítica mejoramos. También ayudó a reescribir partes del informe.")])
g.p("Para que nada dependa de 'creerle a la IA', cada número del informe sale de una consulta real (analisis/analisis.py) que se puede volver a ejecutar, y hay 32 pruebas automáticas que revisan que el sistema siga funcionando.")

# ---------------------------------------------------------------- 7 HERRAMIENTAS
g.cap(0, "Todo lo que usamos")
g.tabla(["Herramienta", "Para qué"], [
    ["SQL Server 2022", "base de datos de ventas y almacén de datos"],
    ["Python (pandas, statsmodels, scipy, scikit-learn)", "análisis, estadística, optimización e IA"],
    ["Flask", "servidor web"],
    ["HTML, CSS y JavaScript", "pantallas de la web"],
    ["SwiftUI, Swift Charts, SceneKit", "app de iPhone"],
    ["Docker y Caddy", "empaquetar todo y dar HTTPS"],
    ["Gemini / Ollama", "modelo de lenguaje de UMA"],
    ["Enterprise Architect y TikZ", "diagramas"],
    ["LaTeX (tectonic)", "informe y guías en PDF"],
    ["PowerPoint (pptxgenjs)", "presentación"],
    ["Git y GitHub", "guardar versiones del código"],
    ["Claude Code y Codex", "asistentes de IA para programar y revisar"],
], "lX")

# ---------------------------------------------------------------- 8 INFORME
g.cap(0, "El informe, punto por punto")
g.p("El informe sigue exactamente la plantilla del docente: los mismos títulos y en el mismo orden. Esta tabla dice qué pusimos en cada parte y cómo cubrimos cada punto.")
g.cap(1, "Parte inicial")
g.tabla(["Sección", "Qué contiene"], [
    ["Resumen ejecutivo", "el problema, lo que hicimos y la recomendación final, en una página"],
    ["Introducción", "presentación del caso Elite Retail y alcance (qué entra y qué no)"],
    ["Marco teórico", "qué es un DSS (Gorry y Scott Morton, Simon, Sprague, Power), BI y Data Warehouse (Kimball, Inmon), estadística, finanzas y optimización"],
    ["Metodología", "Kimball para el almacén de datos y CRISP-DM para el análisis; cómo se reparten en las 6 fases"],
], "lX")
g.cap(1, "Las seis fases")
g.tabla(["Fase y punto", "Cómo lo cubrimos"], [
    ["1. Problema u oportunidad", "diagnóstico con Ishikawa (espina de pescado) y los errores reales encontrados en los datos"],
    ["1. Objetivo", "objetivo general y específicos medibles"],
    ["1. Requerimientos de información", "qué necesita saber cada rol para decidir"],
    ["1. KPIs", "ventas, margen, ticket promedio, crecimiento, clientes en riesgo; cada uno con su fórmula"],
    ["2. Fuentes de datos", "las tablas del sistema de ventas y qué trae cada una"],
    ["2. Integración y limpieza", "el ETL y sus reglas; los errores se anotan, no se borran"],
    ["2. Modelo de datos", "diagrama estrella completo (1 tabla de hechos + 7 dimensiones)"],
    ["2. Construcción del DW", "cuántas filas tiene cada tabla y cómo se carga cada noche"],
    ["3. Análisis exploratorio", "ventas por mes, por tienda y por categoría"],
    ["3. Relaciones y patrones", "correlaciones y ANOVA (prueba que compara promedios de grupos)"],
    ["3. Métodos estadísticos", f"regresiones: el tamaño no explica la venta (p = 0,573), las diferencias entre meses vienen de la cantidad de días; febrero baja por eso"],
    ["3. Interpretación", "qué significan los resultados para el negocio"],
    ["3. Variables y modelo", "qué se puede controlar (precio, promoción) y qué no (temporada); modelo de margen"],
    ["3. Escenarios", "pesimista −9,1 %, base, optimista +4,7 % y sensibilidad: el precio es lo que más pesa"],
    ["4. Indicadores financieros", "margen, ROI, ticket y su evolución"],
    ["4. Alternativas", "5 alternativas con VAN, TIR y periodo de recuperación al 12 % a 3 años"],
    ["4. Impacto financiero", "cuánto gana o pierde la empresa con cada una"],
    ["4. Clientes y mercado", "concentración con el índice HHI por región, tipo de tienda, categoría y proveedor"],
    ["4. Segmentación", "grupos RFM: campeones, en riesgo, nuevos, necesitan atención, perdidos"],
    ["4. Indicadores de marketing", "clientes activos, retención, valor por cliente"],
    ["4. Oportunidades", "recuperar clientes en riesgo y corregir la venta de productos inactivos"],
    ["5. Problema de decisión", "en qué proyectos invertir con £ 12 M y cómo repartir £ 500.000 de promoción"],
    ["5. Variables y restricciones", "sí/no para cada proyecto, techo de dinero, mínimos y máximos por categoría"],
    ["5. Modelo de optimización", "programación entera (cartera) y programación lineal (promoción)"],
    ["5. Mejor alternativa", f"Reactivar clientes + Validar en caja: £ 11 M invertidos, VAN £ {f(R['cartera'].get('van_total', 7410890))}"],
    ["6. Integración", "arquitectura en capas, flujo del ETL y roles"],
    ["6. Visualización de KPIs", "pantallas de la web y del iPhone"],
    ["6. Presentación de resultados", "tabla con los resultados principales"],
    ["6. Recomendaciones", "qué hacer, en qué orden y cómo medirlo"],
], "lX")
g.cap(1, "Parte final")
g.p("Conclusiones por cada objetivo, limitaciones (los datos son sintéticos, el modelo de abandono es experimental, la fecha llega solo a nivel de mes) y bibliografía con 9 fuentes.")

# ---------------------------------------------------------------- 9 RESULTADOS
g.cap(0, "Resultados que hay que saber de memoria")
g.tabla(["Dato", "Valor"], [
    ["Ventas 2025", f"£ {f(K['ventas'])}"], ["Margen", f"{c(K['margen_pct'])} %"], ["Ventas registradas", f"{f(K['transacciones'])}"],
    ["Ventas con algún error", f"{c(Q['ventas_con_algun_problema_pct'])} %"], ["Clientes en riesgo", f"{f(seg['En riesgo (eran buenos)']['clientes'])} ({c(seg['En riesgo (eran buenos)']['pct_ventas'])} % de la venta)"],
    ["Mejor puntaje", "Reactivar clientes: 4,74 de 5, TIR 53,5 %, se paga en 1,4 años"],
    ["Más VAN solo", "Validar en caja: £ 5,08 M"],
    ["Cartera óptima", "Reactivar + Validar: £ 11 M de inversión, VAN £ 7,41 M"],
    ["Cerrar la tienda menos productiva por m²", "pierde £ 387 M: descartada (es la más grande)"],
    ["Promoción óptima", "£ 255.400 de margen vs. £ 247.600 repartiendo igual"],
    ["Escenarios", "pesimista −9,1 %, optimista +4,7 %"],
    ["Pronóstico", "error 16,5 % vs. 24,5 %"],
    ["Ventas raras", "4.991 líneas, £ 25,8 M"],
], "lX")

# ---------------------------------------------------------------- 10 GLOSARIO
g.cap(0, "Glosario")
g.defs([
    ("DSS", "sistema que ayuda a decidir; no decide solo."), ("BI (Inteligencia de negocios)", "convertir datos en información útil para la empresa."),
    ("TPS", "sistema que registra las ventas del día a día."), ("Data Warehouse", "almacén de datos ordenado para analizar."),
    ("ETL", "programa que extrae, revisa y carga los datos."), ("Modelo estrella", "tabla de hechos en el centro y tablas descriptivas alrededor."),
    ("KPI", "indicador clave; un número que dice si vamos bien."), ("Regresión", "fórmula que mide cuánto influye una cosa en otra."),
    ("Valor p", "si es menor a 0,05, la relación es real y no casualidad."), ("R²", "qué parte de la variación explica el modelo (0 a 1)."),
    ("ANOVA", "prueba que compara los promedios de varios grupos."), ("RFM", "Recencia, Frecuencia y Monto de compra de cada cliente."),
    ("VAN", "cuánto gana hoy la empresa con un proyecto, descontando el paso del tiempo."), ("TIR", "rentabilidad anual del proyecto."),
    ("HHI", "índice de concentración: menos de 1.500 repartido, más de 2.500 concentrado."), ("Programación lineal", "método que encuentra el mejor reparto respetando límites."),
    ("Programación entera", "igual, pero con decisiones de sí o no."), ("LLM", "modelo de lenguaje: IA que entiende y escribe texto."),
    ("Kimball", "método para construir almacenes de datos en estrella."), ("CRISP-DM", "ciclo de 6 pasos para proyectos de análisis de datos."),
])
g.guardar("guia_proyecto", "Guia_del_Proyecto.pdf")

# =====================================================================================
# 2. GUÍA DE EXPOSICIÓN (va diapositiva por diapositiva con el PowerPoint)
# =====================================================================================
d = Doc()
d.w(preambulo(), portada("Guía de exposición: qué decir en cada diapositiva", "Documento interno del grupo"), r"\tableofcontents")
d.cap(0, "Plan de la exposición")
d.p("La presentación tiene 15 diapositivas: unos 20 minutos de exposición más 5 de demostración. El docente elige a UNO del grupo para defender y después puede preguntarle a CUALQUIERA. Por eso no hay partes repartidas: los tres tienen que poder exponer las 15 diapositivas y responder cualquier pregunta.")
d.tabla(["Bloque", "Diapositivas", "Tema", "Tiempo"], [
    ["Inicio", "1 a 5", "problema, solución, método y datos", "7 min"],
    ["Resultados", "6 a 10", "análisis, clientes, finanzas, optimización y escenarios", "7 min"],
    ["Sistema y cierre", "11 a 15", "web, iPhone, IA, recomendaciones y cierre", "6 min"],
], "llXl")
d.caja("Cómo prepararse: cada uno ensaya la exposición completa al menos una vez en voz alta, y entre ustedes se hacen las preguntas probables del último capítulo.")
d.caja("Consejo: no leer la diapositiva. Decir la idea con palabras propias y señalar el número grande. Las notas de cada diapositiva en PowerPoint tienen este mismo guion resumido.")

GUION = [
    ("1. Portada", "Elite Retail UK", "Saludar y presentar al grupo. Frase de entrada: 'Elite Retail tenía un millón de ventas registradas, pero no podía usarlas para decidir. Nosotros hicimos un sistema que sí lo permite'."),
    ("2. El problema", "96,2 % · 25 % · 10,8 %", "Contar el caso: 20 tiendas, £ 8.622 M de ventas. Tres números: casi todas las ventas tienen algún error de datos; un cuarto de la venta viene de clientes que se están yendo; se venden productos inactivos. El problema de fondo: no había un lugar único y confiable para decidir."),
    ("3. La solución: un DSS", "las 4 partes", "Explicar qué es un DSS: no decide solo, ayuda a decidir. Recorrer las 4 tarjetas: datos, modelos, conocimiento (UMA) e interfaz. Aclarar que solo lo usan gerente, compras y administrador."),
    ("4. Cómo lo hicimos", "6 fases", "Las 6 fases son las de la plantilla del docente. Kimball nos guió para armar el almacén de datos; CRISP-DM para el análisis. Cada fase usa una materia de la carrera."),
    ("5. Fases 1 y 2: datos", "1.000.000 · 33 s · 1.223.572", "Fase 1 fue el diagnóstico. Fase 2: el ETL copia las ventas cada noche a las 02:00, las revisa y las carga en el modelo estrella. Tarda unos 33 segundos. Los errores no se borran: se anotan para que la empresa los corrija."),
    ("6. Fase 3: análisis", "p = 0,573 · R² = 0,73", "Explicar la regresión como una fórmula que mide cuánto influye algo. Sorpresa: el tamaño de la tienda no explica la venta. Las ventas son parejas todo el año: solo febrero baja porque tiene menos días. Pocos clientes sostienen mucho."),
    ("7. Clientes", "24.516 · 20.679", "RFM: reciente, frecuente y monto. Hay 24.516 campeones y 20.679 en riesgo que valen el 25 % de la venta. Recuperarlos es la gran oportunidad."),
    ("8. Fase 4: alternativas", "VAN y TIR", "Explicar VAN (cuánto gana hoy) y TIR (rentabilidad anual). Validar en caja da más VAN, pero Reactivar clientes gana el puntaje: barata, rápida y con poco riesgo (TIR 53,5 %, se paga en 1,4 años). Cerrar la tienda pierde £ 387 M."),
    ("9. Fase 5: optimización", "£ 7,41 M", "Modelo 1: con £ 12 M, el programa prueba todas las combinaciones y elige Reactivar + Validar (£ 11 M, VAN £ 7,41 M). Modelo 2: los £ 500.000 de promoción van a Electrónica, Hogar y Juguetes y dejan £ 7.800 más que repartir igual."),
    ("10. Escenarios y mercado", "−9,1 % · +4,7 %", "Si todo sale mal el margen cae 9,1 %; si sale bien sube 4,7 %. El precio es lo que más mueve el margen. Con el HHI: no dependemos de ningún proveedor, pero los supermercados pesan mucho."),
    ("11. El sistema web", "3 roles", "Mostrar la pantalla. Cada rol ve solo lo suyo. Mencionar seguridad: contraseñas cifradas, bloqueo tras 5 intentos y HTTPS. Si hay tiempo, demo."),
    ("12. La app de iPhone", "4 puntos", "Mismos datos que la web. Se conecta sola al servidor, es segura (Llavero del iPhone y verificación del certificado) y se puede usar con la voz."),
    ("13. La IA dentro del sistema", "16,5 % · 21.741 · 4.991", "Tres modelos: pronóstico (error 16,5 % contra 24,5 %), riesgo de abandono (experimental, decirlo con honestidad) y ventas raras para revisar. UMA responde preguntas con datos reales y no inventa. Usamos datos reales de un minorista inglés porque los oficiales son inventados."),
    ("14. Recomendaciones", "5 acciones", "Las dos primeras son las que eligió el modelo de optimización. Luego: promoción donde rinde, no cerrar tiendas por tamaño y cuidar el precio."),
    ("15. Cierre", "datos · decisión · acceso", "Resumir en tres ideas y pasar a la demostración o a las preguntas."),
]
d.cap(0, "Guion diapositiva por diapositiva")
for t, n, txt in GUION:
    d.cap(1, t); d.b("Número clave: " + n); d.p(txt)

d.cap(0, "Demostración (5 minutos)")
d.items([
    "Abrir la web y entrar como gerente. Mostrar Resumen (ventas, margen, tendencia).",
    "Ir a Decisiones: mostrar las alternativas con VAN y TIR y aprobar una; explicar aprobar → medir → cerrar.",
    "Preguntarle a UMA: '¿Cuántos clientes están en riesgo?'. Mostrar que responde con el dato real.",
    "Salir y entrar como compras: se ve que no tiene acceso a Clientes.",
    "Abrir la app de iPhone y mostrar el mismo Resumen.",
], "enumerate")
d.caja("Plan B: si falla internet o el servidor, usar las capturas de las diapositivas 11 y 12. UMA puede funcionar sin internet con Ollama.")

d.cap(0, "Preguntas probables")
d.defs([
    ("¿Por qué es un DSS y no solo un tablero?", "porque además de mostrar datos compara alternativas con modelos (VAN, optimización) y ayuda a elegir; un tablero solo muestra."),
    ("¿Qué alternativa gana y por qué?", "por puntaje gana Reactivar clientes (4,74): barata, rápida y de poco riesgo. Con el techo de £ 12 M la combinación óptima es Reactivar + Validar en caja, con VAN £ 7,41 M."),
    ("¿Por qué no cerrar tiendas?", "porque el tamaño no explica la venta y cerrar la menos productiva por m² (que es la más grande) haría perder £ 387 M."),
    ("¿De dónde sale la tasa del 12 %?", "es una tasa de descuento razonable para un minorista; con la sensibilidad mostramos qué pasa si cambian los supuestos."),
    ("¿El modelo de abandono funciona?", "con datos reales sí (AUC 0,796). Con los de Elite no se puede confirmar porque son sintéticos; por eso lo marcamos como experimental."),
    ("¿Usaron IA para hacer el proyecto?", "sí, Claude Code para programar y Codex como revisor. La IA propuso; nosotros definimos el problema, elegimos los métodos, revisamos cada resultado y tomamos las decisiones. Todo se puede volver a ejecutar y hay 32 pruebas automáticas."),
    ("¿Qué hizo la IA y qué hicieron ustedes?", "la IA ayudó a programar y a revisar; nosotros definimos el problema, elegimos los métodos, revisamos cada resultado y tomamos las decisiones. Todo se puede volver a ejecutar."),
    ("¿Qué pasa con los datos con error?", "no se borran: el ETL los anota en una tabla para que la empresa los corrija en el origen."),
    ("¿Qué metodología usaron?", "Kimball para el almacén de datos y CRISP-DM para el análisis, dentro de las 6 fases de la plantilla."),
    ("¿Qué es el HHI?", "un índice de concentración: suma de los cuadrados de las participaciones. Menos de 1.500 es repartido; más de 2.500 es concentrado."),
    ("¿Cómo se actualizan los datos?", "el ETL corre solo cada noche a las 02:00; el administrador ve en su pantalla si salió bien."),
    ("¿Qué limitaciones tiene?", "los datos son sintéticos, la fecha llega solo a nivel de mes y el modelo de abandono es experimental."),
])
d.guardar("guia_defensa", "Guia_Defensa.pdf")
