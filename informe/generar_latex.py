"""Genera el informe en LaTeX (informe/latex/informe.tex) desde analisis/resultados.json y lo compila a PDF con tectonic.
Estructura: las 6 fases de la plantilla del docente + metodología (Kimball, CRISP-DM, Scrum, UML) + anexos ISO/IEC/IEEE 29148 e ISO 22301.
Ejecutar:  .venv/bin/python informe/generar_latex.py
"""
import os, json, subprocess, shutil
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
R = json.load(open(f"{B}/analisis/resultados.json")); K = R["kpis"]
RT, RP, RD, S, O, T, Q = R["regresion_tiendas"], R["regresion_precio"], R["regresion_diaria"], R["escenario_costo_10"], R["optimizacion"], R["tiendas"], R["calidad"]
PB = {x["motivo"]: x for x in Q["problemas"]}; seg = {s["segmento"]: s for s in R["segmentos"]}
INA, PV, MR, FM, AL = R["inactivos"], R["proveedores"], R["margen_rango_productos"], R["fin_mkt"], R["alternativas"]
OUT = f"{B}/informe/latex"; os.makedirs(f"{OUT}/img", exist_ok=True)
for d in (f"{B}/informe/img", f"{B}/analisis/graficos"):   # carpeta autocontenida: se puede subir tal cual a Overleaf
    for fn in os.listdir(d): shutil.copy(f"{d}/{fn}", f"{OUT}/img/{fn}")

def e(x):  # escapa caracteres especiales de LaTeX
    x = str(x)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        x = x.replace(a, b)
    return x
f = lambda n: f"{n:,.0f}".replace(",", ".")
L = []
def w(*t): L.extend(t)
def cap(n, t): w(rf"\chapter[{t.upper()}]{{{t}}}") if n == 0 else w(rf"\{'sub' * (n - 1)}section{{{t}}}")
def p(t): w(e(t), "")
def items(xs, env="itemize"): w(rf"\begin{{{env}}}", *[rf"\item {e(x)}" for x in xs], rf"\end{{{env}}}")
def fig(img, capt, width=0.95):
    w(r"\begin{figure}[H]\centering", rf"\includegraphics[width={width}\linewidth]{{{img}}}", rf"\caption{{{e(capt)}}}", r"\end{figure}")
def tabla(cols, rows, spec=None, capt=None):
    spec = spec or ("X" * len(cols))
    w(r"\begin{table}[H]\centering\small" if capt else r"\begin{center}\small")
    if capt: w(rf"\caption{{{e(capt)}}}")
    w(rf"\begin{{tabularx}}{{\linewidth}}{{{spec}}}", r"\toprule", " & ".join(rf"\textbf{{{e(c)}}}" for c in cols) + r" \\", r"\midrule")
    for r in rows: w(" & ".join(e(x) for x in r) + r" \\")
    w(r"\bottomrule", r"\end{tabularx}", r"\end{table}" if capt else r"\end{center}")

# ---------------- preámbulo y portada (estilo común: estilo_latex.py) ----------------
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_latex import preambulo, portada
w(preambulo(), portada("Elite Retail UK: sistema de soporte a decisiones con inteligencia de negocios", "Informe del Proyecto Integrador"),
  r"\tableofcontents\listoffigures\listoftables")

# ---------------- resumen ejecutivo ----------------
w(r"\chapter*{Resumen ejecutivo}\addcontentsline{toc}{chapter}{RESUMEN EJECUTIVO}")
p(f"Elite Retail UK es una cadena de 20 tiendas del Reino Unido con 1.000.000 de ventas en 2025 (£ {f(K['ventas'])}), 100.000 clientes y 2.000 productos. "
  "El docente entregó el diseño de un Data Warehouse en SQL Server y el dataset oficial del sistema de ventas (TPS).")
p(f"Problema: el Data Warehouse estaba diseñado pero vacío, sin carga ni control de calidad, y el TPS acepta datos inconsistentes: el {Q['ventas_con_algun_problema_pct']} % de las ventas "
  f"tiene al menos un problema (el {PB['Empleado de otra tienda registró la venta']['pct']} % registrada por personal de otra tienda, {INA['productos']} productos inactivos vendidos, "
  f"{f(PB['Email repetido en otro cliente']['filas'])} clientes con email repetido). La empresa no puede medir el resultado de sus decisiones.")
p("Solución: un ETL nocturno automático que integra 1 millón de ventas en unos 33 segundos y marca cada problema con su motivo; el Data Warehouse del docente ampliado "
  "(fecha diaria, inventario, devoluciones, metas, bitácora); y una aplicación web por rol para quienes deciden (gerente, compras y administrador).")
p(f"Resultados: el tamaño de la tienda no explica las ventas (p = {RT['p_m2']}); el precio no explica las unidades (p = {RP['p']}); el programa de fidelidad no diferencia el gasto. "
  f"La matriz de decisión recomienda «{AL['tabla'][0]['alternativa']}», porque corrige la causa raíz y permite medir todas las demás decisiones.")

# ---------------- 1. caso ----------------
cap(0, "Presentación del caso")
cap(1, "La empresa Elite Retail UK")
p("Cadena minorista del Reino Unido con 20 tiendas (físicas, outlets y almacenes online), 2.000 productos en 10 categorías, 100 proveedores, 500 empleados y "
  "100.000 clientes con niveles de fidelidad (Bronze, Silver, Gold y Platinum). Sus ventas se registran en un sistema transaccional (TPS).")
cap(1, "Material entregado por el docente")
items(["Plantilla del Proyecto Integrador con 6 fases y el aporte de cada materia.", "Script DW_Elite_Retail_Destino.sql: modelo estrella en SQL Server (1 hecho y 7 dimensiones), vacío.",
       "Dataset oficial del caso: Elite Retail Transaction Dataset – UK (Kaggle, CC BY 4.0), 1.000.000 de ventas del 01/01/2025 al 30/12/2025."])
cap(1, "Enfoque de sistemas")
tabla(["Elemento", "En Elite Retail"], [("Entradas", "ventas, clientes, productos, compras, conteos de inventario"), ("Procesos", "venta, reposición, integración de datos (ETL), análisis"),
      ("Salidas", "tableros e indicadores por rol, recomendaciones"), ("Retroalimentación", "lo registrado en tienda vuelve al DW y se mide el efecto de cada decisión")], "lX")

# ---------------- 1b. marco teórico ----------------
cap(0, "Marco teórico: sistemas de soporte a decisiones")
p("Un sistema de soporte a decisiones (DSS) es un sistema interactivo que combina datos, modelos y una interfaz sencilla para ayudar a una persona a resolver problemas "
  "semiestructurados: no reemplaza a quien decide, le da información y alternativas evaluadas (Sharda, Delen y Turban, 2018). Este capítulo ubica el proyecto dentro de esa teoría.")
cap(1, "Tipos de decisión (Gorry y Scott Morton)")
p("Gorry y Scott Morton (1971) cruzan el grado de estructura de la decisión con el nivel de la organización (Anthony, 1965). Los DSS son útiles en la zona semiestructurada "
  "de los niveles táctico y estratégico; las decisiones estructuradas y operativas las resuelve el TPS. Por eso el sistema tiene solo los roles gerente, compras y administrador.")
tabla(["Nivel", "Estructurada", "Semiestructurada (zona del DSS)", "No estructurada"], [
 ("Operativo", "registrar una venta, un conteo o una devolución (TPS)", "—", "—"),
 ("Táctico (compras)", "reponer según stock mínimo", "consolidar proveedores, fijar precios y promociones", "—"),
 ("Estratégico (gerente)", "—", "validar en caja, reactivar clientes, rediseñar la fidelidad", "cerrar o reducir una tienda")], "lXXX",
 "Decisiones de Elite Retail en la matriz de Gorry y Scott Morton")
cap(1, "Proceso de decisión de Simon")
p("Simon (1977) describe la decisión en fases: inteligencia (detectar el problema), diseño (crear alternativas), elección (escoger una) e implementación (aplicarla y revisar). "
  "Las 6 fases de la plantilla del docente recorren ese ciclo, y la versión final lo cierra midiendo cada decisión aprobada.")
tabla(["Fase de Simon", "Pregunta", "Dónde está en el proyecto"], [
 ("Inteligencia", "¿qué está pasando?", "Fase 1 (diagnóstico, Ishikawa, KPIs) y Fase 2 (datos confiables en el DW)"),
 ("Diseño", "¿qué podemos hacer?", "Fase 3 (regresiones y escenarios) y Fase 4 (alternativas financieras y de marketing)"),
 ("Elección", "¿cuál conviene más?", "Fase 5 (matriz de decisión y programación lineal)"),
 ("Implementación y revisión", "¿funcionó?", "Fase 6 y registro de decisiones: responsable, meta, avance medido desde el DW e historial")], "llX",
 "El proyecto según el modelo de Simon")
cap(1, "Componentes de un DSS (Sprague)")
p("Sprague (1980) define tres componentes: la base de datos (DBMS), la base de modelos (MBMS) y la interfaz de diálogo (DGMS). Los DSS actuales suman una base de conocimiento "
  "(Power, 2002). Los cuatro están en Elite Retail:")
fig("diag_dss.png", "Componentes de un DSS y su implementación en Elite Retail", 0.92)
tabla(["Componente", "En Elite Retail", "Capítulo"], [
 ("Base de datos", "Data Warehouse en estrella alimentado por un ETL con control de calidad y bitácora", "Fase 2"),
 ("Base de modelos", "regresiones, RFM y CLV, matriz de decisión, programación lineal, pronóstico, riesgo de abandono y anomalías", "Fases 3 a 5"),
 ("Base de conocimiento", "UMA: modelo de lenguaje que responde usando funciones del servidor, limitado por rol", "Extensión"),
 ("Interfaz de diálogo", "aplicación web por rol, app nativa de iPhone, voz y chat", "Fase 6")], "lXl", "Componentes del DSS")
cap(1, "Tipo de DSS")
p("Según la clasificación de Power (2002), Elite Retail es un DSS principalmente orientado a datos (KPIs y calidad desde el DW) y orientado a modelos (estadística y optimización), "
  "con un componente orientado al conocimiento (UMA). No es solo un tablero: además de mostrar datos, evalúa alternativas, recomienda una y mide si la decisión funcionó.")

# ---------------- 2. metodología ----------------
cap(0, "Metodología del proyecto")
p("Este es un proyecto de inteligencia de negocios, no de desarrollo de software a gran escala. Por eso se usan las metodologías propias de BI y, de la ingeniería de software, "
  "solo lo que aporta valor (UML para la aplicación y Scrum para organizar al equipo). La combinación de CRISP-DM con Kimball está documentada en la literatura (Oliveira, 2021).")
cap(1, "Kimball: construcción del Data Warehouse")
p("Ciclo de vida de Kimball (Kimball y Ross, 2013): requisitos del negocio → modelo dimensional (estrella) → diseño y desarrollo del ETL → aplicación de BI → despliegue y mantenimiento. "
  "Se eligió frente a Inmon y Data Vault porque es incremental, orientado a procesos de negocio (ventas) y entrega resultados rápido.")
cap(1, "CRISP-DM: análisis de datos")
tabla(["Fase CRISP-DM", "Dónde se aplica"], [("Comprensión del negocio", "Fase 1 (problema, objetivos, KPIs)"), ("Comprensión de los datos", "Fase 1 y 2 (diagnóstico de calidad)"),
      ("Preparación de los datos", "Fase 2 (ETL, limpieza, modelo estrella)"), ("Modelado", "Fase 3 y 5 (regresiones, RFM, programación lineal)"),
      ("Evaluación", "Fase 4 (matriz de decisión, impacto financiero)"), ("Despliegue", "Fase 6 (aplicación por rol)")], "lX")
cap(1, "Scrum: gestión del proyecto")
p("Se usa Scrum liviano: tres sprints de dos semanas, un product backlog priorizado y reunión breve en cada sesión. Product Owner = docente; Scrum Master y equipo = integrantes del grupo.")
cap(2, "Historias de usuario")
tabla(["ID", "Como...", "quiero...", "para..."], [
 ("HU01", "Gerente", "ver KPIs, calidad y finanzas en una pantalla", "decidir con datos confiables"),
 ("HU02", "Gerente", "comparar alternativas con una matriz", "elegir la mejor inversión"),
 ("HU03", "Gerente", "aprobar una decisión y medir su avance", "saber si funcionó"),
 ("HU04", "Gerente", "preguntar en lenguaje natural (UMA)", "obtener datos sin buscar pantallas"),
 ("HU05", "Compras", "ver proveedores, inactivos y precio vs demanda", "comprar mejor"),
 ("HU06", "Administrador", "ver la bitácora y lanzar la carga", "asegurar continuidad"),
 ("HU07", "Sistema (ETL)", "rechazar o marcar filas con problemas", "no perder ni ensuciar datos")], "llXX", "Historias de usuario")
cap(2, "Product backlog")
tabla(["ID", "Elemento", "Prioridad", "Sprint", "Puntos"], [
 ("PB01", "Diagnóstico del DW y de los datos", "Alta", "1", "5"), ("PB02", "Problema, Ishikawa, objetivos, KPIs", "Alta", "1", "3"),
 ("PB03", "Carga del TPS y ETL con rechazos", "Alta", "2", "8"), ("PB04", "Mejoras al DW (inventario, devoluciones, metas)", "Alta", "2", "5"),
 ("PB05", "Regresiones, RFM, CLV", "Media", "3", "5"), ("PB06", "Matriz de decisión y programación lineal", "Media", "3", "3"),
 ("PB07", "Aplicación web por rol", "Alta", "3", "8"), ("PB08", "Informe, diagramas UML y defensa", "Media", "3", "5")], "lXccc", "Product backlog priorizado")
cap(2, "Estimación PERT")
p("Tiempo esperado te = (o + 4m + p) / 6, en días de trabajo (o = optimista, m = más probable, p = pesimista).")
tabla(["Actividad", "o", "m", "p", "te"], [('Diagnóstico de datos y DW', '2', '3', '5', '3.2'), ('Problema, Ishikawa, objetivos y KPIs', '1', '2', '3', '2.0'), ('Carga del TPS y ETL', '3', '5', '8', '5.2'), ('Data Warehouse y vistas', '2', '3', '5', '3.2'), ('Modelos estadísticos y financieros', '3', '4', '6', '4.2'), ('Optimización y matriz de decisión', '1', '2', '4', '2.2'), ('Aplicación por rol', '4', '6', '9', '6.2'), ('Informe, diagramas y defensa', '2', '3', '5', '3.2')], "Xcccc", "Estimación PERT")
p("Duración total estimada: 29.2 días de trabajo, que caben en los tres sprints.")
cap(2, "Cronograma (Gantt)")
w(r"\begin{center}\small\setlength{\tabcolsep}{2pt}\begin{tabular}{l*{6}{p{1.2cm}}}", r"\textbf{Actividad} & S1 & S2 & S3 & S4 & S5 & S6\\\hline")
for a,ss in [("Diagnóstico y problema",(1,2)),("TPS y ETL",(3,4)),("Data Warehouse",(3,4)),("Modelos y finanzas",(5,5)),("Optimización",(5,6)),("Aplicación",(4,6)),("Informe y defensa",(6,6))]:
    w(e(a)+" & "+" & ".join(r"\cellcolor{acento!60}" if ss[0]<=k<=ss[1] else "" for k in range(1,7))+r"\\")
w(r"\end{tabular}\end{center}", "")
p("S1–S2 = Sprint 1, S3–S4 = Sprint 2, S5–S6 = Sprint 3 (semanas).")
cap(2, "Recursos")
tabla(["Recurso", "Tipo", "Uso"], [("Integrantes del grupo", "humano", "análisis, ETL, aplicación, informe"), ("Docente (Product Owner)", "humano", "revisión y validación"),
 ("SQL Server 2022 en Docker", "software (gratuito)", "TPS y Data Warehouse"), ("Python, Flask, pandas, statsmodels", "software libre", "ETL, análisis, aplicación"),
 ("Enterprise Architect", "software", "diagramas UML 2.5"), ("LaTeX (tectonic)", "software libre", "informe"), ("Computadora personal", "hardware", "desarrollo y pruebas")], "llX", "Recursos del proyecto")
cap(2, "Riesgos del proyecto")
tabla(["Riesgo", "Prob.", "Impacto", "Respuesta"], [
 ("Datos del docente con errores o sintéticos", "Alta", "Alto", "diagnóstico de calidad y reglas de rechazo/advertencia en el ETL"),
 ("Cambio de dataset o de requisitos", "Media", "Alto", "ETL parametrizado; scripts que regeneran todo"),
 ("Falta de tiempo al cierre", "Media", "Medio", "backlog priorizado; lo esencial primero"),
 ("Falla del equipo o pérdida de archivos", "Baja", "Alto", "copias en la nube y respaldo de la base"),
 ("Integrante no disponible", "Media", "Medio", "tareas documentadas y compartidas"),
 ("Herramienta sin licencia (EA en prueba)", "Media", "Bajo", "modelo .qea exportable desde una licencia institucional")], "lccX", "Riesgos del proyecto y respuesta")
cap(1, "UML para la aplicación")
p("De PUDS se toman la lista de actores y casos de uso priorizados y la especificación de un caso de uso. Los diagramas se modelaron en Enterprise Architect siguiendo UML 2.5 (capítulo 8): casos de uso, secuencia, actividad, componentes, despliegue, clases y paquetes.")
cap(1, "Normas de calidad")
items(["ISO/IEC/IEEE 29148:2018: especificación de requisitos (Anexo A). Reemplaza a IEEE 830-1998, cuya estructura de documento se mantiene.", "ISO 22301:2019: continuidad del negocio (Anexo B)."])

# ---------------- 3. Fase 1 ----------------
cap(0, "Fase 1 · Identificación del problema empresarial")
cap(1, "Diagnóstico del diseño del Data Warehouse")
tabla(["#", "Evidencia en el script", "Problema que revela"], [
 ("H1", "Tablas creadas vacías, sin proceso de carga", "Los datos del TPS no llegan al análisis"),
 ("H2", "«Verificar claves naturales contra el TPS»", "Origen no verificado: aparecen inconsistencias graves"),
 ("H3", "Dimensiones tipo 1 (sin historia)", "Se pierde la historia de clientes y productos"),
 ("H4", "Tiempo solo a nivel mes", "No hay análisis diario ni semanal"),
 ("H5", "No hay hecho de inventario", "No se detectan faltantes"),
 ("H6", "CHECK quantity > 0; el TPS no tiene devoluciones", "Las devoluciones no se registran"),
 ("H7", "Sin promociones, canal ni metas", "No se mide el cumplimiento ni las campañas"),
 ("H8", "Email, teléfono y nacimiento en el DW", "Datos personales expuestos (UK GDPR)"),
 ("H9", "Sin bitácora ni respaldo; CREATE INDEX no re-ejecutable", "Una falla no se detecta ni se recupera"),
 ("H10", "Existe otro DW (dw_elite_retail_uk)", "Sin requisitos documentados")], "lXX", "Hallazgos en el diseño entregado")
cap(1, "Diagnóstico de los datos de ventas")
p(f"Al verificar el TPS, el {Q['ventas_con_algun_problema_pct']} % de las ventas presenta al menos una inconsistencia:")
tabla(["Tabla", "Problema", "Filas", "%"], [(x["tabla"], x["motivo"], f(x["filas"]), f"{x['pct']} %") for x in Q["problemas"]], "lXrr", "Problemas de calidad detectados por el ETL")
items(["Inventory Clerks (personal de depósito) registran ventas: falta separación de funciones.", "El TPS no guarda el precio cobrado (solo el de lista): no se miden descuentos ni promociones.",
       f"{PV['n']} proveedores en {PV['paises']} países, ninguno con más del 2 %: no hay estrategia de compras.",
       "Las cifras son demasiado uniformes (tiendas, meses, medios de pago varían menos del 3 %): o no hay gestión diferenciada, o los datos no reflejan la realidad."])
fig("05_calidad.png", "Porcentaje de ventas con problemas de calidad", 0.8)
cap(1, "Diagrama de Ishikawa")
fig("diag_ishikawa.png", "Diagrama causa-efecto del problema central")
cap(1, "Problema central")
w(r"\begin{center}\fcolorbox{acento}{white}{\parbox{0.9\linewidth}{\vspace{4pt}")
p("Elite Retail UK no tiene gobierno de datos: el sistema de ventas acepta datos sin controles y no existe un proceso que los integre, valide y entregue a quien decide. "
  "Por eso la empresa no puede medir el resultado de sus decisiones (tiendas, precios, fidelidad, proveedores) y gestiona a ciegas.")
w(r"\vspace{2pt}}}\end{center}")
cap(1, "Objetivos")
p("Objetivo general: desarrollar un sistema de soporte a decisiones que integre automáticamente los datos de ventas en un Data Warehouse con control de calidad y entregue a quienes deciden "
  "(nivel táctico y estratégico) los indicadores, análisis y modelos que necesita para decidir.")
items(["Diagnosticar con enfoque de sistemas las brechas del diseño y de los datos.", "Automatizar la carga TPS → DW con control de calidad y bitácora.",
       "Analizar estadísticamente qué explica las ventas.", "Evaluar alternativas financieras, de marketing y de optimización.",
       "Entregar tableros por rol y registrar y medir las decisiones tomadas."], "enumerate")
cap(1, "Requerimientos de información")
tabla(["Usuario", "Pregunta que necesita responder"], [("Compras", "¿Qué proveedores y productos convienen?"), ("Gerente", "¿Qué decisiones mejoran el resultado y cuánto valen?"), ("Administrador", "¿La carga funcionó? ¿Los datos son confiables?")], "lX")
cap(1, "Indicadores clave (KPIs)")
tabla(["KPI", "Fórmula", "Valor 2025"], [
 ("Ventas", "suma de cantidad × precio", f"£ {f(K['ventas'])}"), ("Crecimiento", "2.º semestre / 1.er semestre − 1", f"{K['crecimiento_pct']} %"),
 ("Ticket promedio", "ventas / transacciones", f"£ {f(K['ticket_promedio'])}"), ("Margen bruto", "(precio − costo) / precio", f"{K['margen_pct']} %"),
 ("Ventas por m²", "ventas tienda / m²", f"£ {f(T['ventas_m2_min']['ventas_m2'])} – {f(T['ventas_m2_max']['ventas_m2'])}"),
 ("Calidad del dato", "ventas con advertencia / ventas", f"{Q['ventas_con_algun_problema_pct']} %"), ("Avance de una decisión", "(actual − inicial) / (meta − inicial)", "se mide en la app")], "lXr", "Indicadores clave")
cap(1, "Requisitos del sistema")
p("Resumen: carga nocturna incremental, control de calidad con motivo, bitácora, acceso por rol, tableros, modelos y registro y medición de decisiones. Especificación completa en el Anexo A (ISO/IEC/IEEE 29148).")

# ---------------- 4. Fase 2 ----------------
cap(0, "Fase 2 · Construcción y organización de los datos")
cap(1, "Fuentes de datos")
tabla(["Tabla del TPS", "Filas", "Destino en el DW"], [("sales_raw_oltp", "1.000.000", "fact_ventas"), ("customers_master", "100.000", "dim_cliente"),
      ("products_catalog + product_categories", "2.000 / 10", "dim_producto"), ("supplier_directory", "100", "dim_proveedor"), ("store_locations", "20", "dim_tienda"),
      ("staff_records", "500", "dim_empleado"), ("inventario_conteos, devoluciones_registradas (nuevas)", "desde el TPS de la tienda", "fact_inventario, fact_devoluciones")], "Xrl", "Fuentes y destino")
p("Único supuesto: las metas de venta (la fuente no las trae) = promedio mensual de cada tienda + 5 %.")
cap(1, "Integración y limpieza")
p("ETL automatizado en Python (equivalente a un paquete SSIS con SQL Agent): extrae solo lo nuevo (incremental por txn_id), valida cada fila, rechaza las inválidas (cantidad ≤ 0, referencias inexistentes) "
  "y marca con ADVERTENCIA las inconsistentes, sin perder ventas reales. Resultado: 1.000.000 de ventas cargadas, 0 rechazadas, 1.223.572 advertencias, en unos 33 segundos; la segunda ejecución carga 0 filas.")
cap(1, "Modelo de datos")
fig("diag_estrella.png", "Modelo estrella del docente y hechos agregados", 0.85)
p("Se conserva íntegro el modelo del docente y se agregan (02_mejoras_propuestas.sql) fecha diaria, fact_inventario, fact_devoluciones, fact_metas, etl_bitacora, etl_rechazos y vistas sin datos personales.")
cap(1, "Construcción del Data Warehouse")
p("Capas de datos (nomenclatura de la industria): Bronce = tablas del TPS tal cual; Plata = datos validados por el ETL con advertencias y bitácora; Oro = modelo estrella listo para el análisis y la app.")

# ---------------- 5. Fase 3 ----------------
cap(0, "Fase 3 · Análisis estadístico y modelización")
cap(1, "Análisis exploratorio")
fig("01_ventas_mensuales.png", "Ventas mensuales 2025", 0.85)
p(f"Las ventas son muy estables: variación mensual de {R['variacion_mensual_cv_pct']} % y crecimiento de {K['crecimiento_pct']} % entre semestres. La mejor y la peor tienda difieren {T['dif_mejor_peor_pct']} %, "
  f"aunque el tamaño varía ×{T['m2_max_min']}. Se necesita el {R['pareto_productos']['pct_productos_80_ventas']} % de los productos para llegar al 80 % de las ventas.")
cap(1, "Definición de variables")
tabla(["Variable", "Tipo", "Fuente"], [("Ventas (£), unidades", "dependiente", "fact_ventas"), ("Tamaño de tienda (m²)", "independiente", "dim_tienda"),
      ("Mes, día de la semana", "independiente categórica", "dim_tiempo"), ("Precio, costo", "independiente / parámetro", "dim_producto"), ("Presupuesto por categoría", "decisión", "modelo de optimización")], "Xll")
cap(1, "Regresión 1: tamaño de tienda y ventas")
p(f"Modelo: ventas = β0 + β1·m² + mes (n = {RT['n']} tienda-mes). R² = {RT['r2']} (ajustado {RT['r2_aj']}), pero β1 = £ {f(RT['coef_m2'])} no es significativo (p = {RT['p_m2']}). "
  f"El tamaño de la tienda no explica sus ventas; solo influye el mes. Ejemplo: {T['ventas_m2_min']['tienda']} vende £ {f(T['ventas_m2_min']['ventas_m2'])} por m², frente a £ {f(T['ventas_m2_max']['ventas_m2'])} de {T['ventas_m2_max']['tienda']}.")
fig("04_tamano_vs_ventas.png", "Tamaño de la tienda vs ventas", 0.75)
cap(1, "Regresión 2: precio y unidades")
p(f"Modelo log-log por producto (n = {RP['n']}): elasticidad = {RP['elasticidad']}, p = {RP['p']}, R² = {RP['r2']}. {RP['lectura']}. Los precios se fijan sin relación con la demanda.")
cap(1, "Regresión 3: ventas diarias")
p(f"Modelo: ventas del día = tendencia + día de la semana (n = {RD['n']}). R² = {RD['r2']}, p = {RD['p_modelo']}: no hay patrón semanal (variación diaria {RD['cv_diario_pct']} %).")
cap(1, "Interpretación de resultados")
p("Que casi nada sea significativo es en sí un hallazgo: tiendas, precios, fidelidad y medios de pago rinden igual. O no existe gestión diferenciada, o los datos no reflejan la realidad; en ambos casos las decisiones actuales no se pueden evaluar.")
cap(1, "Análisis de escenarios")
p(f"Si los 3 proveedores principales ({', '.join(S['proveedores'])}) suben su costo un 10 %, el margen cae £ {f(S['perdida'])} (a {S['margen_pct_nuevo']} %). El impacto es bajo porque las compras están dispersas.")

# ---------------- 6. Fase 4 ----------------
cap(0, "Fase 4 · Análisis financiero y de marketing")
cap(1, "Indicadores financieros")
tabla(["Indicador", "Valor", "Lectura"], [("Margen bruto", f"{FM['margen_bruto_pct']} %", f"de {MR['min']} % a {MR['max']} % por producto"),
      ("Ventas por m²", f"£ {f(FM['ventas_por_m2'])}", "muy desigual entre tiendas"), ("Ventas por empleado", f"£ {f(FM['ventas_por_empleado'])}", "no atribuible (95 % en otra tienda)"),
      ("Productos inactivos vendidos", f"{INA['productos']}", f"{INA['pct']} % de las ventas")], "lrX")
cap(1, "Evaluación de alternativas de decisión")
p(f"Método: matriz multicriterio. {AL['criterios']}. Montos estimados con supuestos declarados, a validar en un piloto.")
tabla(["Alternativa", "Inversión £", "Beneficio £/año", "ROI", "Puntaje"], [(x["alternativa"], f(x["inversion"]), f(x["beneficio"]), f"{f(x['roi_pct'])} %", x["puntaje"]) for x in AL["tabla"]], "Xrrrr", "Matriz de decisión")
items([f"{x['alternativa']}: {x['supuesto']}." for x in AL["tabla"]])
fig("07_alternativas.png", "Puntaje por alternativa", 0.85)
cap(1, "Impacto financiero de las decisiones")
p(f"Mejor alternativa: «{AL['tabla'][0]['alternativa']}». No es la de mayor ROI, pero combina ROI alto, bajo riesgo y facilidad, y corrige la causa raíz que hoy impide medir las demás. "
  f"Recuperar el 10 % del gasto de los clientes «en riesgo» equivale a unas £ {f(seg['En riesgo (eran buenos)']['ventas'] * .1)}.")
cap(1, "Análisis de clientes y segmentación")
fig("06_rfm.png", "Segmentos RFM: porcentaje de ventas", 0.75)
tabla(["Segmento", "Clientes", "% ventas", "Decisión"], [(s["segmento"], f(s["clientes"]), f"{s['pct_ventas']} %", {"Campeones": "programa VIP, preventa",
      "En riesgo (eran buenos)": "llamada del equipo de ventas + incentivo", "Necesitan atención": "campaña por email", "Nuevos / prometedores": "incentivo a la segunda compra",
      "Perdidos": "campaña masiva de bajo costo"}.get(s["segmento"], "")) for s in R["segmentos"]], "lrrX", "Segmentación RFM y acción")
cap(1, "Indicadores de marketing")
tabla(["Indicador", "Valor"], [("Gasto anual por cliente", f"£ {f(FM['gasto_anual_cliente'])}"), ("Frecuencia media", f"{FM['frecuencia_media']} compras/año"),
      ("Retención (ambos semestres)", f"{FM['retencion_pct']} %"), ("CLV (valor de vida del cliente)", f"£ {f(FM['clv'])}"),
      ("Top 20 % de clientes", f"{R['pct_ventas_top20_clientes']} % de las ventas")] + [(f"Gasto por cliente {x['nivel']}", f"£ {f(x['ventas_por_cliente'])}") for x in R["fidelidad"]], "Xr")
p(f"{FM['clv_supuesto']}. El gasto por cliente es casi idéntico en todos los niveles de fidelidad: el programa no diferencia a los clientes.")
cap(1, "Oportunidades comerciales")
items(["Rediseñar la fidelidad con beneficios reales por nivel.", f"Reactivar a los {f(seg['En riesgo (eran buenos)']['clientes'])} clientes en riesgo.",
       "Depurar el catálogo (productos inactivos) y la base de clientes (emails repetidos).", "Medir promociones guardando el precio cobrado."])

# ---------------- 7. Fase 5 ----------------
cap(0, "Fase 5 · Optimización y toma de decisiones")
cap(1, "Problema de decisión")
p(f"Repartir £ {f(O['presupuesto'])} de promoción entre las 10 categorías para maximizar el margen neto.")
cap(1, "Variables y restricciones")
items(["Variable: x_i = £ invertidos en la categoría i.", f"Objetivo: maximizar la suma de (2 · margen_i − 1) · x_i.", f"Restricciones: suma de x_i ≤ {f(O['presupuesto'])}; 25.000 ≤ x_i ≤ 100.000.", f"Supuesto: {O['supuesto']}."])
cap(1, "Modelo de optimización")
p("Programación lineal resuelta con el método HiGHS (scipy.optimize.linprog), equivalente a Excel Solver.")
tabla(["Categoría", "Margen %", "Presupuesto £"], [(r["categoria"], r["margen_pct"], f(r["presupuesto"])) for r in O["reparto"]], "Xrr", "Reparto óptimo del presupuesto")
cap(1, "Mejor alternativa")
p(f"Margen neto óptimo £ {f(O['margen_neto_optimo'])} frente a £ {f(O['margen_neto_uniforme'])} con reparto igual. Se priorizan: " + ", ".join(r["categoria"] for r in O["reparto"] if r["presupuesto"] > 25000) + ".")

# ---------------- 8. Fase 6 ----------------
cap(0, "Fase 6 · Integración y solución de Business Intelligence")
cap(1, "Arquitectura de la solución")
fig("diag_arquitectura.png", "Arquitectura: TPS → ETL → Data Warehouse → aplicación → decisión")
cap(1, "Actores")
tabla(["Actor", "Descripción"], [("Jefe de compras", "analiza proveedores, categorías, precios y modelos (nivel táctico)"),
 ("Gerente general", "consulta KPIs y modelos, decide entre alternativas, aprueba y mide decisiones (nivel estratégico)"), ("Administrador", "supervisa la carga y la calidad de datos (nivel técnico)"),
 ("Programador de tareas (cron)", "dispara la carga nocturna del ETL a las 02:00 (crontab de la Mac)")], "lX", "Actores del sistema")
p("Se dejaron solo los roles que deciden. Un DSS apoya decisiones semiestructuradas de los niveles táctico y estratégico; registrar ventas, conteos o devoluciones es trabajo del sistema transaccional (TPS) de la tienda, no del DSS. Por eso vendedor y encargado no son usuarios del sistema.")
cap(1, "Lista de casos de uso priorizada")
tabla(["CU", "Nombre", "Actor", "Prioridad"], [("CU01", "Consultar resumen y KPIs", "Gerente general", "Alta"), ("CU02", "Consultar clientes y segmentos", "Gerente general", "Media"),
 ("CU03", "Evaluar alternativas de decisión", "Gerente general", "Alta"), ("CU04", "Aprobar y medir una decisión", "Gerente general", "Alta"), ("CU05", "Cambiar estado de una decisión", "Gerente general", "Media"),
 ("CU06", "Analizar proveedores y categorías", "Jefe de compras", "Media"), ("CU07", "Consultar calidad de datos", "Gerente general", "Alta"), ("CU08", "Preguntar a UMA (asistente IA)", "Todos", "Media"),
 ("CU09", "Consultar modelos estadísticos", "Jefe de compras / Gerente general", "Media"), ("CU10", "Ejecutar carga ETL", "Administrador / Programador de tareas", "Alta"),
 ("CU11", "Revisar bitácora y control de calidad", "Administrador", "Media"), ("CU12", "Validar sesión y rol", "(incluido por CU04, CU05 y CU10)", "Alta")], "llXc", "Casos de uso priorizados")
cap(1, "Especificación: CU04 Aprobar y medir una decisión")
tabla(["Campo", "Contenido"], [("Actor", "Gerente general"), ("Propósito", "convertir una alternativa de la matriz en una decisión con responsable, plazo y meta, y saber si funcionó"),
 ("Precondición", "sesión iniciada con rol gerente (incluye CU12) y alternativa evaluada en la matriz (CU03)"),
 ("Flujo principal", "1. elige una alternativa; 2. indica responsable, fecha límite, indicador y meta; 3. el sistema valida y toma del DW el valor inicial del indicador; 4. guarda la decisión, el evento «Aprobada» y la medición inicial; 5. la decisión aparece en Seguimiento; 6. después, el sistema mide el valor actual y muestra el avance"),
 ("Alternativo", "datos inválidos (meta igual al valor inicial, fecha falsa, número no finito): el sistema rechaza y explica el motivo"),
 ("Postcondición", "decisión registrada, auditable en el historial y con su avance visible")], "lX", "Especificación del caso de uso CU04")
p("Los diagramas se hicieron en Enterprise Architect 17.2 (versión de prueba, por eso la marca de agua) con UML 2.5 y C4. El inventario con evidencia y las dudas están en docs/DIAGRAMAS.md; lo que no existe en el código se marca «propuesto». La demostración se hace desde la Mac; el celular entra con su navegador por la Wi-Fi.")
cap(1, "Diagrama de casos de uso")
fig("uml_casos_uso.png", "Casos de uso (UML 2.5). Actores principales a la izquierda; el cron es actor secundario")
cap(1, "Diagrama de despliegue")
fig("uml_despliegue.png", "Despliegue real: todo corre LOCAL en la Mac (Docker Compose y cron); PC y celular entran por HTTPS; Kaggle y GitHub son EXTERNOS")
cap(1, "Diagrama de paquetes en 4 capas")
fig("uml_paquetes.png", "Paquetes en 4 capas con dependencias «use» hacia abajo")
cap(1, "Modelo C4")
fig("c4_1_contexto.png", "C4 nivel 1: contexto")
fig("c4_2_contenedores.png", "C4 nivel 2: contenedores")
fig("c4_3_componentes.png", "C4 nivel 3: componentes de la API web")
fig("c4_4_codigo.png", "C4 nivel 4: código del módulo de seguridad")
cap(1, "Diagrama de clases del Data Warehouse")
fig("uml_clases_dw.png", "Modelo estrella como clases con multiplicidades y «enumeration»")
cap(1, "Diagramas de secuencia")
fig("uml_sec_login.png", "SD1 Iniciar sesión (CU12)")
fig("uml_sec_decision.png", "SD2 Aprobar y medir una decisión (CU04)")
fig("uml_sec_etl.png", "SD3 Ejecutar carga ETL (CU10)")
fig("uml_sec_gerente.png", "SD4 Consultar KPIs del gerente (CU07)")
cap(1, "Máquinas de estados")
fig("uml_est_carga.png", "ST1 Carga del ETL (etl_bitacora)")
fig("uml_est_venta.png", "ST2 Venta del TPS dentro del ETL")
fig("uml_est_sesion.png", "ST3 Sesión del usuario")
cap(1, "Diagrama de actividad")
fig("uml_actividad_etl.png", "Actividad con carriles: de la venta en tienda a la decisión medida")
cap(1, "Diagrama de componentes e interfaces")
fig("uml_componentes.png", "Componentes con interfaces ofrecidas (bola) y requeridas (enchufe)")
cap(1, "Aplicación por rol")
tabla(["Rol", "Nivel", "Qué ve y decide"], [("Gerente", "estratégico", "resumen, clientes, decisiones (aprobar y medir), análisis y calidad de datos"), ("Compras", "táctico", "proveedores, categorías, precios y promociones"), ("Administrador", "técnico", "bitácora, calidad, ejecutar carga")], "llX", "Roles y nivel de decisión")
for img, c in [("web_resumen.jpg", "Gerente (web): resumen con la cifra principal, ventas vs meta y decisiones prioritarias"),
               ("web_clientes.jpg", "Gerente (web): clientes, grupos y qué hacer con cada uno"),
               ("web_decisiones.jpg", "Gerente (web): registro de decisiones en 4 pasos"),
               ("web_analisis.jpg", "Gerente (web): análisis en lenguaje de negocio (el detalle técnico queda plegado)"),
               ("web_calidad.jpg", "Gerente (web): calidad de datos con alertas explicadas")]:
    fig(img, c, 0.9)
for img, c in [("web_compras.jpg", "Compras (web): proveedores, categorías y qué hacer"), ("web_admin.jpg", "Administrador (web): estado de las cargas y calidad")]:
    fig(img, c, 0.9)
cap(1, "Visualización de KPIs")
p("Diseño basado en referencias open source (shadcn/ui, MIT, y Tremor, Apache-2.0): barra lateral por rol, una tarjeta principal naranja con la cifra más importante de cada pantalla, pocos KPIs, listas con barras y la lista de qué hacer, con el mínimo de texto. Cada pantalla dice de cuándo son los datos («Datos al 5 dic 2026, 19:18»). Los números usan coma decimal (96,2 %) y fechas legibles (31 mar 2026). Las tablas técnicas quedan plegadas en «Detalle técnico». Modo oscuro automático, accesible (WCAG 2.1 AA) y adaptado a celular.")
cap(1, "Plan de continuidad")
p("Resumen: bitácora con estado, ETL incremental e idempotente, respaldo diario, servidor alterno; RTO 4 h y RPO 24 h. Plan completo en el Anexo B (ISO 22301).")

# ---------------- 8b. versión 1.6 ----------------
cap(0, "Extensión de la solución: seguimiento de decisiones, app móvil e IA")
p("Un sistema de soporte a decisiones no termina en el tablero: debe ayudar a decidir y luego medir si la decisión funcionó. Esta versión cierra ese ciclo y lleva el sistema al iPhone.")
cap(1, "Registro y seguimiento de decisiones")
p("El gerente elige una alternativa de la matriz y la aprueba asignando responsable, fecha límite, indicador (ventas del mes, margen % o ticket promedio) y meta. El sistema guarda el valor inicial del indicador y calcula el avance:")
w(r"\[ \text{avance} = \frac{\text{valor actual} - \text{valor inicial}}{\text{meta} - \text{valor inicial}} \times 100 \]")
items(["Estados: Aprobada → En curso → Hecha, o Descartada (con motivo obligatorio). Las transiciones inválidas se rechazan.",
       "Mediciones: automáticas desde el DW (último mes) o manuales con nota; todo cambio queda en un historial de auditoría (tabla decision_eventos).",
       "Si el indicador empeora, el avance sale negativo y se muestra «Empeoró»; si pasa la fecha límite, se marca «vencida».",
       "Base de datos: sql/04_decisiones.sql crea decisiones, decision_eventos y decision_mediciones con restricciones CHECK; la app solo puede insertar y cambiar el estado (mínimo privilegio)."])
fig("web_decisiones.jpg", "Pantalla Decisiones: en seguimiento, por decidir y cerradas", 0.9)
cap(1, "Aplicación nativa para iPhone")
p("App «Elite Retail» hecha en SwiftUI (no es una copia de la web dentro del teléfono): mismas pestañas por rol que la web, gráficos con Swift Charts, modo oscuro, exportación a Excel (CSV) y UMA en 3D. Las credenciales se guardan en el Llavero de iOS y la conexión usa HTTPS con el certificado del servidor de la empresa.")
w(r"\begin{figure}[H]\centering\includegraphics[width=0.24\linewidth]{ios_resumen.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_decisiones.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_analisis.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_calidad.jpg}\caption{App iPhone: Resumen, Decisiones, Análisis y Calidad}\end{figure}")
items([       "Decisiones: confirmación antes de cambiar el estado y motivo obligatorio al descartar; si falla, lo avisa (no falla en silencio).",
       "Cada pantalla indica la fecha de los datos y se puede actualizar deslizando hacia abajo."])
cap(1, "UMA: asistente con inteligencia artificial")
p("UMA responde preguntas en lenguaje natural por chat o por voz. No inventa cifras: usa «herramientas» (funciones del servidor) que consultan el DW, y cada rol solo puede usar las suyas. Usa Gemini (en internet) y, si no hay conexión, un modelo local con Ollama.")
tabla(["Modelo entrenado", "Qué hace", "Resultado"], [
 ("Pronóstico estacional", "proyecta las ventas de los próximos 3 meses con la estacionalidad de un minorista real del Reino Unido (UCI)", "error 16,5 % frente a 24,5 % del método ingenuo"),
 ("Riesgo de abandono (Gradient Boosting)", "probabilidad de que un cliente deje de comprar", "AUC 0,80 con datos reales; 0,50 en Elite (datos sintéticos): se muestra como EXPERIMENTAL"),
 ("Anomalías (Isolation Forest)", "detecta las ventas más raras para revisar", "4.991 líneas (0,5 %) por £ 25,8 M")], "lXX", "Modelos de IA entrenados por el equipo")
cap(1, "UMA en 3D y conexión automática")
p("En la versión 1.7 UMA tiene el mismo cuerpo en 3D en la web y en el iPhone: casco naranja, visor oscuro, ojos y boca de luz, antena y un aro que gira. Reacciona a lo que hace: mira a los lados cuando espera, late cuando escucha, mueve la cabeza cuando piensa y mueve la boca cuando habla; además parpadea.")
tabla(["", "Web", "iPhone"], [
 ("Tecnología", "WebGL (gráficos 3D del navegador), sin librerías externas", "SceneKit (motor 3D de Apple)"),
 ("Método", "raymarching con funciones de distancia con signo (SDF) en un shader", "malla 3D con materiales físicos (PBR) y luces"),
 ("Dónde aparece", "botón flotante, cabecera del chat y grande al abrir el chat", "flotando abajo a la derecha y grande en el chat"),
 ("Interacción", "se gira con el mouse o el dedo", "se gira con el dedo"),
 ("Si no hay 3D", "vuelve a la cara plana (SVG)", "se puede elegir otra cara en Ajustes")], "lXX", "Cómo se hizo UMA en 3D")
p("Método web, explicado simple: para cada píxel se lanza un «rayo» desde la cámara y se avanza a saltos; en cada paso una fórmula dice a qué distancia está la superficie más cercana (esfera de la cabeza, elipsoide del visor, cápsulas de ojos y boca, cilindros de las orejas, toroide del aro). Cuando la distancia es casi cero, el rayo tocó a UMA y se pinta con luz difusa, brillo especular y borde iluminado (Fresnel). Todo corre en la tarjeta gráfica, respeta la política de seguridad CSP (no carga nada de afuera) y se detiene si el usuario pidió reducir animaciones.")
p("Conexión automática del iPhone: al abrir, la app prueba en 3 segundos el servidor guardado y, si no responde, las direcciones conocidas de la Mac (Wi-Fi de la oficina o hotspot del iPhone), y se queda con la que contesta. Antes, al cambiar de red, la app esperaba 90 segundos y parecía colgada.")
cap(1, "Seguridad y calidad del software")
items(["Cada rol ve solo lo suyo, también el gerente (RF-04); probado con pruebas automáticas.",
       "Usuario de base de datos de mínimo privilegio: la app no puede leer datos personales ni borrar tablas.",
       "HTTPS (Caddy), token CSRF en toda escritura, CSP estricta, contraseñas con hash, límite de intentos de login.",
       "Validación de entradas (números finitos, fechas reales, meta distinta del valor inicial).",
       "32 pruebas automáticas (unitarias, API, tableros, contrato OpenAPI e integración)."])
cap(1, "Revisión externa y mejoras de experiencia de usuario")
p("El trabajo se sometió a una revisión independiente con otro asistente de IA (Codex) en tres enfoques: técnico (nota 6,5/10, 19 hallazgos), diseño visual (6,5/10) y experiencia de usuario (5,5/10, evaluación heurística de Nielsen). Se corrigieron los hallazgos graves:")
tabla(["Hallazgo", "Corrección"], [
 ("El gerente heredaba los permisos de todos los roles", "cada rol solo accede a lo suyo"),
 ("El modelo de abandono no funciona con datos sintéticos", "se rotula experimental con advertencia"),
 ("Las decisiones no se podían medir ni auditar", "mediciones, historial y transiciones válidas"),
 ("Registrar en iPhone guardaba 0 si el campo estaba vacío", "validación y confirmación antes de guardar"),
 ("Números y textos técnicos (manager_id, 96.2)", "lenguaje de negocio y coma decimal"),
 ("No se sabía de cuándo eran los datos", "fecha de la última carga en cada pantalla"),
 ("El botón de UMA tapaba datos en el iPhone", "UMA flota abajo con espacio reservado al final de cada pantalla")], "XX", "Hallazgos de la revisión externa y su corrección")

# ---------------- 9. conclusiones ----------------
cap(0, "Conclusiones y recomendaciones")
cap(1, "Conclusiones")
items([f"El problema no era la falta de datos, sino que no eran confiables ni llegaban a quien decide ({Q['ventas_con_algun_problema_pct']} % de ventas con alguna advertencia).",
       "El sistema integra 1 millón de ventas en segundos, marca cada problema y entrega a cada rol lo que necesita.",
       "El tamaño de la tienda, el precio y el nivel de fidelidad no explican las ventas: las decisiones actuales no tienen efecto medible."])
cap(1, "Recomendaciones")
items(["Validar en caja empleado + tienda + producto activo (mejor alternativa de la matriz).", f"Revisar las tiendas grandes con baja venta por m² (×{T['m2_max_min']} de tamaño, mismas ventas).",
       "Rediseñar el programa de fidelidad.", f"Consolidar proveedores ({PV['n']} en {PV['paises']} países) y depurar catálogo y clientes.", "Piloto de 3 meses midiendo con el DW."], "enumerate")
cap(1, "Limitaciones y trabajo futuro")
items(["El dataset es sintético y muy uniforme; no trae metas ni precio cobrado.", "Los montos de la matriz de decisión son supuestos a validar.", "Trabajo futuro: historia de cambios (SCD2), pronóstico de demanda e integración con el TPS en tiempo real."])

# ---------------- bibliografía ----------------
w(r"\begin{thebibliography}{9}\addcontentsline{toc}{chapter}{BIBLIOGRAFÍA}")
for k, b in sorted([("chapman", "Chapman, P. et al. (2000). CRISP-DM 1.0: Step-by-step data mining guide. SPSS."),
             ("chicaiza", "Chicaiza Palate, C. (2022). Desarrollo de una propuesta de inteligencia de negocios en el área de ventas de la empresa Amnufarvet utilizando la metodología Kimball. UNACH."),
             ("anthony", "Anthony, R. N. (1965). Planning and Control Systems: A Framework for Analysis. Harvard University."),
             ("gorry", "Gorry, G. A. y Scott Morton, M. S. (1971). A framework for management information systems. Sloan Management Review, 13(1), 55-70."),
             ("ieee830", "IEEE (1998). IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications."),
             ("iso29148", "ISO/IEC/IEEE (2018). ISO/IEC/IEEE 29148:2018 Systems and software engineering — Life cycle processes — Requirements engineering."),
             ("iso22301", "ISO (2019). ISO 22301:2019 Security and resilience — Business continuity management systems — Requirements."),
             ("kimball", "Kimball, R. y Ross, M. (2013). The Data Warehouse Toolkit (3.ª ed.). Wiley."),
             ("power", "Power, D. J. (2002). Decision Support Systems: Concepts and Resources for Managers. Quorum Books."),
             ("oliveira", "Oliveira, N. F. (2021). Tesis de maestría (modelo combinado de minería de datos y data warehousing). ISCTE – Instituto Universitário de Lisboa. https://repositorio.iscte-iul.pt/bitstream/10071/23699/1/master_nicole_furtado_oliveira.pdf"),
             ("schwaber", "Schwaber, K. y Sutherland, J. (2020). La Guía de Scrum."),
             ("sharda", "Sharda, R., Delen, D. y Turban, E. (2018). Business Intelligence, Analytics, and Data Science: A Managerial Perspective (4.ª ed.). Pearson."),
             ("simon", "Simon, H. A. (1977). The New Science of Management Decision (ed. revisada). Prentice Hall."),
             ("sprague", "Sprague, R. H. (1980). A framework for the development of decision support systems. MIS Quarterly, 4(4), 1-26."),
             ("taylson", "Taylson, N. (2025). Elite Retail Transaction Dataset – UK [Dataset]. Kaggle. CC BY 4.0.")], key=lambda x: x[1]):
    w(rf"\bibitem{{{k}}} {e(b)}")
w(r"\end{thebibliography}")

# ---------------- anexos ----------------
w(r"\appendix")
cap(0, "Especificación de requisitos (ISO/IEC/IEEE 29148)")
cap(1, "Introducción")
items(["Propósito: definir los requisitos del sistema de soporte a decisiones de Elite Retail UK.", "Alcance: carga TPS → DW con control de calidad, análisis y aplicación por rol. No modifica el TPS (RF-08 queda propuesto).",
       "Definiciones: TPS, DW, ETL, KPI, RTO (tiempo de recuperación), RPO (pérdida máxima de datos).", "Referencias: ISO/IEC/IEEE 29148:2018 (sucesora de IEEE 830-1998), ISO 22301:2019, script del docente, dataset oficial."])
cap(1, "Descripción general")
items(["Perspectiva: se ubica entre el TPS y los usuarios de negocio (figura de arquitectura).", "Funciones: integrar, validar, almacenar, analizar, mostrar por rol, registrar y medir decisiones.",
       "Usuarios: gerente (estratégico, semanal), compras (táctico, semanal) y administrador (técnico). Vendedores y encargados usan el TPS, no el DSS.", "Restricciones: SQL Server; UK GDPR; servidor local.",
       "Supuestos: el TPS está disponible cada noche; metas = promedio + 5 % hasta que la empresa defina las suyas."])
cap(1, "Requisitos específicos")
tabla(["ID", "Requisito", "Prioridad", "Verificación"], [
 ("RF-01", "Carga nocturna incremental TPS → DW", "Alta", "2.ª ejecución = 0 filas"), ("RF-02", "Rechazar inválidas y marcar inconsistentes con motivo", "Alta", "tabla etl_rechazos"),
 ("RF-03", "Bitácora de cada carga", "Alta", "etl_bitacora OK/ERROR"), ("RF-04", "Acceso por rol", "Alta", "rol sin permiso → error 403"),
 ("RF-05", "Aprobar, seguir y medir decisiones", "Alta", "avance calculado e historial auditable"), ("RF-06", "KPIs, calidad, modelos y matriz", "Alta", "pantallas del gerente"),
 ("RF-07", "Ejecutar la carga desde la app", "Media", "botón del administrador"), ("RF-08", "(Propuesto) validar en caja empleado, tienda y producto activo", "Alta", "0 % de esas advertencias"),
 ("RNF-01", "Cargar 1 millón de ventas en < 5 min", "Alta", "medido ~33 s"), ("RNF-02", "Contraseñas con hash; análisis sin datos personales", "Alta", "tabla usuarios, vista anónima"),
 ("RNF-03", "ETL idempotente", "Alta", "re-ejecución probada"), ("RNF-04", "RTO < 4 h, RPO ≤ 24 h", "Alta", "simulacro semestral"),
 ("RNF-05", "Funciona sin internet", "Media", "librerías locales")], "lXll", "Requisitos funcionales y no funcionales")

cap(0, "Plan de continuidad del negocio (ISO 22301)")
p("Estructura según el ciclo PDCA: contexto (cl. 4), liderazgo (cl. 5), planificación (cl. 6), operación (cl. 8), evaluación (cl. 9) y mejora (cl. 10).")
cap(1, "Contexto, alcance y roles")
tabla(["Rol", "Responsabilidad"], [("Gerente general", "aprueba el plan y los recursos"), ("Administrador del DW", "respaldos, cargas y recuperación"),
      ("Analista de BI", "valida datos y tableros tras recuperar"), ("Gerente general", "decide con el último respaldo mientras se recupera el sistema")], "lX")
cap(1, "Análisis de impacto (BIA)")
tabla(["Proceso", "Impacto si se detiene", "RTO", "RPO"], [("TPS de ventas", "no se puede vender", "1 h", "0"), ("ETL nocturno", "decisiones con datos de ayer", "4 h", "24 h"),
      ("Data Warehouse", "sin tableros ni análisis", "4 h", "24 h"), ("Aplicación por rol", "sin consultas ni registros", "8 h", "24 h")], "lXll", "Análisis de impacto en el negocio")
cap(1, "Evaluación de riesgos")
tabla(["Riesgo", "Prob.", "Impacto", "Tratamiento"], [("Falla de la carga", "media", "medio", "bitácora ERROR, re-ejecución idempotente"), ("Caída del servidor", "baja", "alto", "respaldo diario + servidor alterno"),
      ("Datos inconsistentes", "alta", "alto", "validaciones del ETL, corrección en origen"), ("Acceso indebido", "media", "alto", "roles, hash, vista anónima"), ("Ransomware", "baja", "alto", "copia fuera de línea semanal")], "lllX", "Riesgos y tratamiento")
cap(1, "Procedimiento de recuperación")
items(["Detectar (bitácora en ERROR o DW sin respuesta).", "Comunicar al gerente y a las tiendas.", "Restaurar el último respaldo en el servidor alterno.",
       "Re-ejecutar el ETL (carga solo lo pendiente).", "Validar filas y KPIs contra el día anterior.", "Cerrar el incidente y registrar la lección aprendida."], "enumerate")
cap(1, "Evaluación y mejora")
p("Simulacro de restauración cada semestre. Indicadores: tiempo real de recuperación vs RTO, cargas fallidas por mes, % de ventas con advertencias. Las no conformidades generan acciones correctivas (PDCA).")

cap(0, "Manual de uso de la aplicación")
items(["Abrir Docker Desktop (contenedores elite_mssql, app y caddy encendidos).", "Abrir https://localhost en la computadora (o la IP de la Mac desde el celular, en la misma Wi-Fi).",
       "Elegir el rol de prueba e ingresar la contraseña (archivo .env, no se comparte).", "Compras: revisar proveedores, categorías y precios.", "Gerente: Resumen → Clientes → Decisiones (aprobar una opción, iniciar, medir) → Análisis → Calidad de datos.",
       "Administrador: pulsar «Ejecutar carga ahora» y revisar la bitácora.", "iPhone: abrir la app Elite Retail, iniciar sesión y usar las pestañas; UMA en 3D flota abajo a la derecha: tócala para abrir el chat."], "enumerate")

cap(0, "Archivos del proyecto")
tabla(["Carpeta / archivo", "Contenido"], [("sql/", "script original del docente y mejoras"), ("datos/cargar_tps_oficial.py", "carga del dataset oficial en el TPS"),
      ("etl/etl_elite_retail.py", "ETL incremental con control de calidad"), ("analisis/analisis.py", "KPIs, regresiones, RFM, alternativas y optimización"),
      ("app/", "aplicación web por rol y asistente UMA"), ("ios/", "app nativa para iPhone (SwiftUI)"), ("tests/", "32 pruebas automáticas"), ("informe/", "informe, presentación, guía de defensa y diagramas")], "lX")
w(r"\end{document}")

open(f"{OUT}/informe.tex", "w").write("\n".join(L))
r = subprocess.run(["tectonic", "-X", "compile", "informe.tex"], cwd=OUT, capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-3000:])
if os.path.exists(f"{OUT}/informe.pdf"): shutil.copy(f"{OUT}/informe.pdf", f"{B}/informe/Informe_Elite_Retail_LaTeX.pdf"); print("PDF listo")
