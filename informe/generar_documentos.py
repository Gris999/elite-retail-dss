"""Genera BORRADORES del informe (.docx), la presentación (.pptx) y la guía de defensa (.docx) desde analisis/resultados.json.
Son borradores: el grupo debe revisarlos, completarlos y redactarlos con sus palabras."""
import os, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PPt
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.shapes import MSO_SHAPE

B = os.path.dirname(os.path.abspath(__file__)) + "/.."
R = json.load(open(f"{B}/analisis/resultados.json")); K = R["kpis"]; G = f"{B}/analisis/graficos"; I = f"{B}/informe/img"
f = lambda n: f"{n:,.0f}".replace(",", ".")
RT, RP, RD, S, O, T, Q = R["regresion_tiendas"], R["regresion_precio"], R["regresion_diaria"], R["escenario_costo_10"], R["optimizacion"], R["tiendas"], R["calidad"]
PB = {x["motivo"]: x for x in Q["problemas"]}
seg = {s["segmento"]: s for s in R["segmentos"]}
EMP, INA, PV, MR = PB["Empleado de otra tienda registró la venta"], R["inactivos"], R["proveedores"], R["margen_rango_productos"]
FUENTE = ("Datos: «Elite Retail Transaction Dataset – UK» (Kaggle, N. Taylson, CC BY 4.0), enviado por el docente como dataset oficial del caso. "
          "Es el sistema transaccional (TPS) de la empresa: 1.000.000 de ventas del 01/01/2025 al 30/12/2025, 100.000 clientes, 2.000 productos, "
          "10 categorías, 20 tiendas, 500 empleados y 100 proveedores, con costos y precios reales del catálogo. Único supuesto: las metas de venta "
          "(la fuente no las trae): promedio mensual de cada tienda + 5 %.")
HALLAZGOS = [
 ("H1", "Las tablas del DW se crean vacías y no existe proceso de carga", "Los datos del TPS no llegan al análisis", "Datos / gestión"),
 ("H2", "«Verificar claves naturales contra el TPS antes del ETL»", "Origen no verificado: al verificarlo aparecen inconsistencias graves", "Técnico"),
 ("H3", "Dimensiones tipo 1, sin historización (SCD2)", "Se pierde la historia de clientes, productos y tiendas", "Técnico / marketing"),
 ("H4", "Tiempo solo a nivel mes (AAAAMM)", "No hay análisis diario ni semanal", "Operativo"),
 ("H5", "No existe hecho de inventario (solo reorder_level)", "No se detectan faltantes ni quiebres de stock", "Operativo / logística"),
 ("H6", "CHECK quantity > 0 y el TPS no tiene devoluciones", "Las devoluciones no se registran", "Calidad / comercial"),
 ("H7", "Sin promociones, canal ni metas", "No se mide el efecto de campañas ni el cumplimiento", "Marketing / finanzas"),
 ("H8", "Email, teléfono, nacimiento y dirección en el DW", "Datos personales expuestos (UK GDPR)", "Legal / seguridad"),
 ("H9", "Sin bitácora ni respaldo; CREATE INDEX no re-ejecutable", "Una carga fallida no se detecta ni se recupera", "Continuidad (ISO 22301)"),
 ("H10", "Existe «dw_elite_retail_uk» y se crea otro DW «destino»", "Sin requisitos documentados de qué decisiones apoyar", "Sistemas (IEEE 830)"),
]
ROLES = [("Vendedor (cajero)", "Operativo", "Ventas vs meta, clientes a contactar (60+ días sin volver), productos que más vende"),
         ("Encargado de tienda", "Operativo / táctico", "Cumplimiento de meta, margen, rotación; REGISTRA conteos de inventario y devoluciones"),
         ("Jefe de compras", "Táctico", "Proveedores (100 en 86 países), categorías, inactivos, Pareto, precio vs demanda, optimización"),
         ("Gerente general", "Estratégico", "KPIs, calidad de datos, ventas por m², fidelidad, RFM, modelos y recomendaciones"),
         ("Administrador", "Técnico", "Bitácora del ETL, control de calidad, tablas, ejecutar carga, plan de continuidad")]

def tabla(d, cols, rows):
    t = d.add_table(rows=1, cols=len(cols)); t.style = "Light Grid Accent 1"
    for i, h in enumerate(cols): t.rows[0].cells[i].text = h
    for r in rows:
        c = t.add_row().cells
        for i, x in enumerate(r): c[i].text = str(x)
    return t

def anexo_ieee830(d):
    d.add_page_break(); d.add_heading("Anexo A · Especificación de Requisitos de Software (IEEE 830-1998)", 1)
    d.add_heading("1. Introducción", 2)
    for t in ["1.1 Propósito: definir los requisitos del sistema de soporte a decisiones de Elite Retail UK para el equipo de desarrollo y la gerencia.",
              "1.2 Alcance: carga automática TPS → DW con control de calidad, análisis estadístico y aplicación web por rol. No incluye modificar el TPS (se deja como requisito propuesto RF-08).",
              "1.3 Definiciones: TPS (sistema transaccional de ventas), DW (Data Warehouse), ETL (extracción, transformación y carga), KPI (indicador clave), RTO/RPO (tiempo y punto de recuperación).",
              "1.4 Referencias: IEEE Std 830-1998; ISO 22301:2019; script DW_Elite_Retail_Destino.sql; dataset oficial del caso.",
              "1.5 Visión general: la sección 2 describe el producto y la 3 los requisitos verificables."]: d.add_paragraph(t)
    d.add_heading("2. Descripción general", 2)
    for t in ["2.1 Perspectiva del producto: se ubica entre el TPS existente y los usuarios de negocio (ver diagrama de arquitectura).",
              "2.2 Funciones: integrar, validar, almacenar, analizar y mostrar información por rol; registrar inventario y devoluciones.",
              "2.3 Características de los usuarios: vendedor y encargado (operativo, uso diario), compras (táctico, semanal), gerente (estratégico, mensual), administrador (técnico).",
              "2.4 Restricciones: SQL Server (definido por el docente); datos personales protegidos (UK GDPR); ejecución en servidor local.",
              "2.5 Supuestos y dependencias: el TPS está disponible cada noche; las metas se calculan como promedio + 5 % hasta que la empresa defina las suyas."]: d.add_paragraph(t)
    d.add_heading("3. Requisitos específicos", 2)
    tabla(d, ["ID", "Requisito", "Prioridad", "Verificación"], [
        ("RF-01", "Cargar cada noche, de forma incremental, las ventas nuevas del TPS al DW", "Alta", "2.ª ejecución carga 0 filas (probado)"),
        ("RF-02", "Rechazar filas inválidas y marcar inconsistentes con su motivo", "Alta", "etl_rechazos: 1.223.572 advertencias"),
        ("RF-03", "Registrar cada carga en una bitácora (inicio, fin, estado, filas)", "Alta", "etl_bitacora con estado OK/ERROR"),
        ("RF-04", "Autenticar usuarios y mostrar a cada rol solo su información", "Alta", "rol sin permiso recibe error 403"),
        ("RF-05", "Registrar conteos de inventario y devoluciones desde la tienda", "Media", "registro aparece en el DW tras la carga"),
        ("RF-06", "Mostrar KPIs, calidad de datos, modelos y matriz de decisión", "Alta", "pantallas del gerente"),
        ("RF-07", "Ejecutar la carga manualmente desde la app (administrador)", "Media", "botón «Ejecutar carga ahora»"),
        ("RF-08", "(Propuesto al TPS) Validar en caja empleado, tienda y producto activo", "Alta", "0 % de ventas con esas advertencias"),
        ("RNF-01", "Rendimiento: cargar 1 millón de ventas en < 5 min", "Alta", "medido: ~33 s"),
        ("RNF-02", "Seguridad: contraseñas cifradas (hash) y análisis sin datos personales", "Alta", "tabla usuarios + vista v_cliente_anonimo"),
        ("RNF-03", "Confiabilidad: ETL idempotente, no duplica", "Alta", "re-ejecución probada"),
        ("RNF-04", "Disponibilidad: recuperación en < 4 h (RTO) y pérdida máxima de 24 h (RPO)", "Alta", "prueba semestral del plan (Anexo B)"),
        ("RNF-05", "Usabilidad: cada rol encuentra su decisión principal en la primera pantalla", "Media", "prueba con usuarios")])

def anexo_iso22301(d):
    d.add_page_break(); d.add_heading("Anexo B · Plan de continuidad del negocio (ISO 22301:2019)", 1)
    d.add_paragraph("Estructura según el ciclo PDCA de la norma: contexto (cl. 4), liderazgo (cl. 5), planificación (cl. 6), operación: análisis de impacto, "
                    "evaluación de riesgos, estrategias y planes (cl. 8), evaluación (cl. 9) y mejora (cl. 10).")
    d.add_heading("B.1 Contexto y alcance", 2)
    d.add_paragraph("Alcance: TPS de ventas, proceso ETL, Data Warehouse y aplicación de decisiones. Partes interesadas: gerencia, tiendas, compras, TI y clientes (datos personales).")
    d.add_heading("B.2 Liderazgo y roles", 2)
    tabla(d, ["Rol", "Responsabilidad"], [("Gerente general", "Aprueba el plan y los recursos"), ("Administrador del DW", "Ejecuta respaldos, cargas y recuperación"),
        ("Analista de BI", "Valida datos y tableros tras la recuperación"), ("Encargados de tienda", "Registran en papel si la app no está disponible y lo cargan después")])
    d.add_heading("B.3 Análisis de impacto en el negocio (BIA)", 2)
    tabla(d, ["Proceso / activo", "Impacto si se detiene", "RTO", "RPO"], [
        ("TPS de ventas", "No se puede vender: crítico", "1 h", "0 (lo gestiona el TPS)"), ("ETL nocturno", "Decisiones con datos de ayer", "4 h", "24 h"),
        ("Data Warehouse", "Sin tableros ni análisis", "4 h", "24 h"), ("Aplicación por rol", "Sin consultas ni registros de tienda", "8 h", "24 h")])
    d.add_heading("B.4 Evaluación de riesgos", 2)
    tabla(d, ["Riesgo", "Prob.", "Impacto", "Tratamiento"], [
        ("Falla de la carga nocturna", "Media", "Medio", "Bitácora con estado ERROR, alerta y re-ejecución idempotente"),
        ("Caída del servidor / disco", "Baja", "Alto", "Respaldo completo diario + servidor alterno"),
        ("Datos corruptos o inconsistentes", "Alta", "Alto", "Validaciones del ETL, tabla de rechazos, corrección en origen"),
        ("Acceso indebido / fuga de datos personales", "Media", "Alto", "Roles, contraseñas con hash, vista anónima"),
        ("Ransomware", "Baja", "Alto", "Copia de respaldo fuera de línea semanal")])
    d.add_heading("B.5 Estrategias y procedimiento de recuperación", 2)
    for t in ["1. Detectar: la bitácora muestra ERROR o el DW no responde.", "2. Comunicar al gerente y a las tiendas (canal acordado).",
              "3. Restaurar el último respaldo del DW en el servidor alterno.", "4. Re-ejecutar el ETL: carga solo lo pendiente (incremental).",
              "5. Validar con el analista: filas cargadas y KPIs vs día anterior.", "6. Cerrar el incidente y registrar la lección aprendida."]:
        d.add_paragraph(t)
    d.add_heading("B.6 Evaluación y mejora", 2)
    d.add_paragraph("Prueba del plan cada semestre (simulacro de restauración); indicadores: tiempo real de recuperación vs RTO, cargas fallidas por mes, % de ventas con advertencias. "
                    "Las no conformidades generan acciones correctivas (ciclo PDCA).")

def build_informe():
    d = Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2.3)
    d.add_heading("Proyecto Integrador · Elite Retail UK", 0)
    d.add_paragraph("Sistema de soporte a decisiones con inteligencia de negocios — enfoque de sistemas\n"
                    "Materia: Sistemas para el Soporte a la Toma de Decisiones · UAGRM – FICCT · Docente: Ing. Jesús Bautista\n"
                    "Integrantes: ______________________ · ______________________ · ______________________\nFecha: diciembre de 2026")
    d.add_paragraph("BORRADOR — revisar, completar y redactar con sus propias palabras antes de entregar.").runs[0].bold = True
    d.add_paragraph(FUENTE).runs[0].italic = True

    d.add_heading("1. Presentación del caso", 1)
    d.add_paragraph("Elite Retail UK es una cadena minorista del Reino Unido con 20 tiendas (físicas, outlets y almacenes online), 2.000 productos en 10 categorías, "
        "100 proveedores, 500 empleados y 100.000 clientes con niveles de fidelidad (Bronze, Silver, Gold, Platinum). Sus ventas se registran en un sistema "
        "transaccional (TPS). El docente entregó la plantilla del Proyecto Integrador, el script DW_Elite_Retail_Destino.sql (modelo estrella en SQL Server, "
        "1 hecho y 7 dimensiones, vacío) y el dataset oficial del TPS.")
    d.add_paragraph("Enfoque de sistemas: entradas (ventas, clientes, compras), procesos (venta, reposición, integración de datos), salidas (información para "
                    "decidir) y retroalimentación (medir el efecto de cada decisión y corregir).")

    d.add_heading("2. Fase 1 · Identificación del problema empresarial", 1)
    d.add_heading("2.1 Diagnóstico del diseño del DW (evidencia en el script)", 2)
    tabla(d, ["#", "Evidencia en el script", "Problema que revela", "Enfoque"], HALLAZGOS)
    d.add_heading("2.2 Diagnóstico de los datos del TPS", 2)
    d.add_paragraph(f"Al verificar las claves del TPS (como pide el propio script) el {Q['ventas_con_algun_problema_pct']} % de las ventas presenta al menos una inconsistencia:")
    tabla(d, ["Tabla", "Problema", "Filas", "%"], [(x["tabla"], x["motivo"], f(x["filas"]), f"{x['pct']} %") for x in Q["problemas"]])
    d.add_picture(f"{G}/05_calidad.png", width=Cm(14))
    d.add_paragraph("Ninguna venta se pierde: el ETL las carga marcadas como ADVERTENCIA y las reporta. Pero mientras el TPS acepte esto, no se puede evaluar "
                    "a vendedores ni tiendas, el catálogo está desactualizado y el programa de fidelidad no identifica bien a los clientes.")
    d.add_heading("2.3 Ishikawa (causa-efecto)", 2)
    d.add_picture(f"{I}/diag_ishikawa.png", width=Cm(16))
    for k, v in {"Datos": "H1, H2 + empleados de otra tienda, ventas antes del registro, productos inactivos, emails repetidos",
                 "Tecnología": "H3, H4, H9; el TPS no valida tienda-empleado-producto al vender", "Procesos": "H5, H6 (sin conteos ni registro de devoluciones)",
                 "Gestión": "H7, H10 (sin metas ni requisitos); gerentes de tienda inexistentes en personal", "Legal / seguridad": "H8",
                 "Personas": "sin responsables de la calidad del dato ni de la carga"}.items():
        d.add_paragraph(f"{k}: {v}", style="List Bullet")
    d.add_heading("2.4 Problema central", 2)
    d.add_paragraph("La gerencia y los equipos de Elite Retail UK no disponen de información integrada, confiable y oportuna para decidir: el Data Warehouse "
                    "está diseñado pero vacío y sin carga automatizada, y el sistema de ventas acepta datos inconsistentes (empleados de otra tienda, "
                    "productos inactivos, clientes duplicados). Por eso no pueden medir el desempeño de tiendas y vendedores ni evaluar si sus "
                    "decisiones (tamaño de tiendas, fidelidad, precios, proveedores) funcionan.")

    d.add_heading("2.5 Objetivos del proyecto", 2)
    d.add_paragraph("General: desarrollar un sistema de soporte a decisiones que integre automáticamente los datos de ventas en un Data Warehouse con control "
                    "de calidad y entregue a cada nivel (operativo, táctico y estratégico) los indicadores, análisis y modelos que necesita para decidir.")
    for o in ["Diagnosticar con enfoque de sistemas las brechas del diseño y de los datos.", "Automatizar la carga TPS → DW con control de calidad y bitácora.",
              "Analizar estadísticamente qué explica las ventas (tamaño de tienda, precio, tiempo).", "Evaluar alternativas financieras, de marketing y de optimización.",
              "Entregar tableros por rol y registrar en tienda los datos que faltaban (inventario y devoluciones)."]:
        d.add_paragraph(o, style="List Number")

    d.add_heading("2.6 Requerimientos de información y KPIs", 2)
    tabla(d, ["KPI", "Fórmula", "Valor 2025"], [
        ("Ventas", "Σ cantidad × precio de lista", f"£ {f(K['ventas'])}"), ("Crecimiento", "Ventas 2.º semestre / 1.er semestre − 1", f"{K['crecimiento_pct']} %"),
        ("Ticket promedio", "Ventas / transacciones", f"£ {f(K['ticket_promedio'])}"), ("Clientes activos", "Clientes distintos con compra", f(K["clientes"])),
        ("Margen bruto", "(precio − costo) / precio", f"{K['margen_pct']} %"), ("Ventas por m²", "Ventas tienda / m²", f"£ {f(T['ventas_m2_min']['ventas_m2'])} – £ {f(T['ventas_m2_max']['ventas_m2'])}"),
        ("Calidad del dato", "Ventas con advertencia / ventas", f"{Q['ventas_con_algun_problema_pct']} %"), ("Exactitud de inventario", "Conteos sin diferencia / conteos", "se mide desde la app")])

    d.add_heading("2.7 Requisitos del sistema (resumen · ERS completa según IEEE 830 en el Anexo A)", 2)
    for r in ["RF-01 Cargar cada noche, de forma incremental, las ventas nuevas del TPS al DW.", "RF-02 Rechazar las filas inválidas (cantidad ≤ 0, referencias inexistentes) y marcar con ADVERTENCIA las inconsistentes, con su motivo.",
              "RF-03 Registrar cada carga en una bitácora (inicio, fin, estado, filas).", "RF-04 Autenticar usuarios y mostrar a cada rol solo su información.",
              "RF-05 Permitir al encargado registrar conteos de inventario y devoluciones.", "RF-06 Mostrar KPIs, calidad de datos, modelos y recomendaciones a la gerencia.",
              "RF-07 (propuesto al TPS) Validar en caja que empleado, tienda y producto activo coincidan."]:
        d.add_paragraph(r, style="List Bullet")
    for r in ["RNF-01 La carga de 1 millón de ventas debe terminar en menos de 5 minutos (medido: ~33 s).", "RNF-02 Contraseñas cifradas; el análisis no usa datos personales.",
              "RNF-03 El ETL debe ser idempotente: re-ejecutarlo no duplica datos (verificado: 2.ª carga = 0 filas).", "RNF-04 Respaldo diario; recuperación en menos de 4 horas.",
              "Restricción: SQL Server (definido por el diseño del docente)."]:
        d.add_paragraph(r, style="List Bullet")

    d.add_heading("3. Fase 2 · Construcción y organización de los datos", 1)
    d.add_paragraph(FUENTE)
    tabla(d, ["Tabla del TPS (dataset)", "Filas", "Dimensión / hecho del DW"], [
        ("sales_raw_oltp", "1.000.000", "fact_ventas"), ("customers_master", "100.000", "dim_cliente"), ("products_catalog + product_categories", "2.000 / 10", "dim_producto"),
        ("supplier_directory", "100", "dim_proveedor"), ("store_locations", "20", "dim_tienda"), ("staff_records", "500", "dim_empleado"),
        ("payment_method (de las ventas)", "4", "dim_metodo_pago"), ("inventario_conteos / devoluciones_registradas (nuevas, desde la app)", "—", "fact_inventario / fact_devoluciones")])
    d.add_paragraph("Modelo: se conserva íntegro el modelo estrella del docente y se agregan (02_mejoras_propuestas.sql) fecha diaria, fact_inventario, "
                    "fact_devoluciones, fact_metas, etl_bitacora, etl_rechazos y vistas sin datos personales.")
    d.add_picture(f"{I}/diag_estrella.png", width=Cm(14))
    d.add_paragraph("Capas de datos (nomenclatura de la industria): Bronce = tablas del TPS tal cual; Plata = datos validados por el ETL con advertencias y bitácora; "
                    "Oro = modelo estrella listo para el análisis y la app.")
    d.add_paragraph("ETL automatizado (equivalente a un paquete SSIS con SQL Agent): 1.000.000 de ventas leídas y cargadas, 0 rechazadas y 1.223.572 advertencias "
                    "de calidad registradas, en ~33 segundos; la segunda ejecución carga 0 filas (incremental). El precio de venta se toma del catálogo "
                    "(retail_price) porque el TPS no guarda el precio cobrado: otra brecha del sistema origen.")

    d.add_heading("4. Fase 3 · Análisis estadístico y modelización", 1)
    d.add_picture(f"{G}/01_ventas_mensuales.png", width=Cm(15.5))
    d.add_paragraph(f"Las ventas son muy estables: variación mensual de {R['variacion_mensual_cv_pct']} % y crecimiento de {K['crecimiento_pct']} % entre semestres. "
                    f"La mejor y la peor tienda difieren solo {T['dif_mejor_peor_pct']} %, aunque el tamaño varía ×{T['m2_max_min']}. Se necesita el "
                    f"{R['pareto_productos']['pct_productos_80_ventas']} % de los productos para llegar al 80 % de las ventas y el 20 % de los clientes genera el "
                    f"{R['pct_ventas_top20_clientes']} %. Interpretación: no hay gestión diferenciada (todo rinde igual) y los datos no permiten atribuir resultados.")
    d.add_heading("4.0 Definición de variables empresariales", 2)
    tabla(d, ["Variable", "Tipo", "Definición", "Fuente"], [
        ("Ventas (£)", "Dependiente", "Σ cantidad × precio de lista", "fact_ventas"), ("Unidades", "Dependiente", "Σ cantidad", "fact_ventas"),
        ("Tamaño de tienda (m²)", "Independiente", "square_footage", "dim_tienda"), ("Mes / día de la semana", "Independiente (categórica)", "fecha de la venta", "dim_tiempo / fecha_venta"),
        ("Precio", "Independiente", "retail_price del producto", "dim_producto"), ("Costo", "Parámetro", "unit_cost del producto", "dim_producto"),
        ("Presupuesto por categoría", "Decisión", "£ de promoción asignados", "modelo de optimización")])
    d.add_heading("4.1 Regresión 1: ventas por tienda y mes", 2)
    d.add_paragraph(f"Modelo: ventas = β0 + β1·m² + mes (n = {RT['n']} tienda-mes). R² = {RT['r2']} (ajustado {RT['r2_aj']}), pero el coeficiente de m² "
                    f"(£ {f(RT['coef_m2'])}) no es significativo (p = {RT['p_m2']}): el tamaño de la tienda NO explica sus ventas; solo influye el mes. "
                    f"Decisión: revisar las tiendas grandes (ej. {T['ventas_m2_min']['tienda']}: £ {f(T['ventas_m2_min']['ventas_m2'])} por m², frente a "
                    f"£ {f(T['ventas_m2_max']['ventas_m2'])} de {T['ventas_m2_max']['tienda']}).")
    d.add_picture(f"{G}/04_tamano_vs_ventas.png", width=Cm(13))
    d.add_heading("4.2 Regresión 2: precio vs unidades", 2)
    d.add_paragraph(f"Modelo log-log por producto (n = {RP['n']}): elasticidad = {RP['elasticidad']}, p = {RP['p']}, R² = {RP['r2']}. {RP['lectura']}. "
                    "Los precios no responden a la demanda: antes de cambiarlos se recomiendan pruebas controladas por tienda medidas en el DW.")
    d.add_heading("4.3 Regresión 3: ventas diarias", 2)
    d.add_paragraph(f"Modelo: ventas_día = tendencia + día de la semana (n = {RD['n']}). R² = {RD['r2']}, p = {RD['p_modelo']}: no hay patrón semanal "
                    f"(variación diaria {RD['cv_diario_pct']} %).")
    d.add_heading("4.4 Análisis de escenarios", 2)
    d.add_paragraph(f"Si los 3 proveedores principales ({', '.join(S['proveedores'])}) suben su costo un 10 %, el margen cae £ {f(S['perdida'])} "
                    f"(a {S['margen_pct_nuevo']} %). El impacto es bajo porque las compras están muy dispersas ({PV['n']} proveedores en {PV['paises']} países; "
                    f"los 3 primeros = {PV['top3_pct']} %).")

    d.add_heading("5. Fase 4 · Análisis financiero y de marketing", 1)
    FM = R["fin_mkt"]; AL = R["alternativas"]
    d.add_heading("5.1 Indicadores financieros y de marketing", 2)
    tabla(d, ["Indicador", "Valor", "Lectura"], [("Margen bruto", f"{FM['margen_bruto_pct']} %", "alto, pero muy desigual por producto"),
        ("Ventas por m²", f"£ {f(FM['ventas_por_m2'])}", "de £ 28.925 a £ 209.594 según la tienda"), ("Ventas por empleado", f"£ {f(FM['ventas_por_empleado'])}", "no atribuible: 95 % registrado en otra tienda"),
        ("Gasto anual por cliente", f"£ {f(FM['gasto_anual_cliente'])}", f"{FM['frecuencia_media']} compras al año"), ("Retención (compra en ambos semestres)", f"{FM['retencion_pct']} %", "casi todos vuelven"),
        ("CLV (valor de vida del cliente)", f"£ {f(FM['clv'])}", FM["clv_supuesto"])])
    d.add_heading("5.2 Evaluación de alternativas de decisión e impacto financiero", 2)
    d.add_paragraph(f"Método: matriz multicriterio. {AL['criterios']}. Inversión y beneficio son estimaciones con supuestos declarados (a validar en un piloto).")
    tabla(d, ["Alternativa", "Inversión £", "Beneficio anual £", "ROI", "Puntaje"], [(x["alternativa"], f(x["inversion"]), f(x["beneficio"]), f"{f(x['roi_pct'])} %", x["puntaje"]) for x in AL["tabla"]])
    for x in AL["tabla"]: d.add_paragraph(f"{x['alternativa']}: {x['supuesto']}.", style="List Bullet")
    d.add_picture(f"{G}/07_alternativas.png", width=Cm(14))
    d.add_paragraph(f"Mejor alternativa: «{AL['tabla'][0]['alternativa']}». No es la de mayor ROI, pero combina ROI alto, bajo riesgo y facilidad, y además corrige la causa raíz (los datos) que hoy impide medir las demás.")
    d.add_heading("5.3 Clientes, segmentación y oportunidades comerciales", 2)
    d.add_paragraph(f"Margen bruto real {K['margen_pct']} %, pero el margen por producto va de {MR['min']} % a {MR['max']} % ({MR['bajo_60']} productos por debajo de 60 %). "
                    f"Se vendieron {INA['productos']} productos marcados como inactivos (£ {f(INA['ventas'])}, {INA['pct']} % de las ventas).")
    d.add_paragraph("Fidelidad: el gasto por cliente es casi idéntico en todos los niveles (" + ", ".join(f"{x['nivel']} £ {f(x['ventas_por_cliente'])}" for x in R["fidelidad"])
                    + "). El programa no diferencia a los clientes: hay que rediseñarlo.")
    d.add_picture(f"{G}/06_rfm.png", width=Cm(13))
    tabla(d, ["Segmento RFM", "Clientes", "% ventas", "Decisión"], [(s["segmento"], f(s["clientes"]), f"{s['pct_ventas']} %", {
        "Campeones": "Programa VIP, preventa", "En riesgo (eran buenos)": "Contacto del vendedor + incentivo de reactivación",
        "Necesitan atención": "Campaña por email", "Nuevos / prometedores": "Incentivo a la segunda compra", "Perdidos": "Campaña masiva de bajo costo"}.get(s["segmento"], "")) for s in R["segmentos"]])
    d.add_paragraph(f"Impacto: recuperar el 10 % del valor de los clientes «en riesgo» equivale a ≈ £ {f(seg['En riesgo (eran buenos)']['ventas'] * .1)}.")

    d.add_heading("6. Fase 5 · Optimización y toma de decisiones", 1)
    d.add_paragraph(f"Problema: repartir £ {f(O['presupuesto'])} de promoción entre las 10 categorías para maximizar el margen neto. Variables: inversión por categoría. "
                    f"Restricciones: total ≤ presupuesto; entre £ 25.000 y £ 100.000 por categoría. Supuesto: {O['supuesto']}. Método: programación lineal "
                    f"(equivalente a Excel Solver). Resultado: £ {f(O['margen_neto_optimo'])} frente a £ {f(O['margen_neto_uniforme'])} con reparto igual; se priorizan: "
                    + ", ".join(r["categoria"] for r in O["reparto"] if r["presupuesto"] > 25000) + ".")

    d.add_heading("7. Fase 6 · Integración y solución de Business Intelligence", 1)
    d.add_picture(f"{I}/diag_arquitectura.png", width=Cm(16))
    d.add_paragraph("Arquitectura: TPS → ETL nocturno (validación, advertencias, bitácora) → Data Warehouse SQL Server → servicio web con usuarios por rol → "
                    "decisión → registros en tienda (conteos, devoluciones) que vuelven al TPS y al DW (retroalimentación).")
    tabla(d, ["Rol", "Nivel de decisión", "Qué ve y qué decide"], ROLES)
    for img, cap in [("app_gerente", "Gerente: resumen ejecutivo"), ("app_finanzas", "Gerente: finanzas y matriz de decisión"), ("app_compras", "Compras: proveedores y categorías"), ("app_vendedor", "Vendedor: desempeño y clientes a contactar"),
                     ("app_encargado", "Encargado: meta, rotación y conteos"), ("app_admin", "Administrador: bitácora y control de calidad")]:
        d.add_picture(f"{I}/{img}.jpg", width=Cm(15.5)); d.add_paragraph(cap).runs[0].italic = True
    d.add_heading("7.1 Plan de continuidad (resumen · plan completo según ISO 22301 en el Anexo B)", 2)
    d.add_paragraph("Activos críticos: TPS, ETL, DW y aplicación. Riesgos: falla de la carga, caída del servidor, datos corruptos, acceso indebido. Medidas: bitácora con "
                    "estado OK/ERROR, ETL incremental e idempotente, respaldo completo diario, servidor alterno, usuarios por rol con contraseñas cifradas. "
                    "RTO 4 h · RPO 24 h. Responsables: administrador del DW y analista de BI. Prueba del plan cada semestre.")

    d.add_heading("8. Conclusiones y recomendaciones", 1)
    for r in [f"El problema no era solo técnico: el DW estaba vacío y el TPS acepta datos inconsistentes ({Q['ventas_con_algun_problema_pct']} % de ventas con alguna advertencia).",
              "El sistema integra 1 millón de ventas en segundos, marca cada problema con su motivo y entrega a cada rol lo que necesita para decidir.",
              "Corregir el origen: validar en caja empleado + tienda + producto activo; depurar clientes duplicados y registrar a los gerentes de tienda en personal.",
              f"Revisar las tiendas grandes con baja venta por m² (×{T['m2_max_min']} de tamaño, mismas ventas).",
              "Rediseñar el programa de fidelidad: hoy no cambia el comportamiento de compra.",
              f"Consolidar proveedores ({PV['n']} en {PV['paises']} países) y retirar del catálogo o reactivar formalmente los {INA['productos']} productos inactivos.",
              "Limitaciones: el dataset es sintético (datos muy uniformes) y no trae metas ni precio cobrado; validar con un piloto en la empresa."]:
        d.add_paragraph(r, style="List Bullet")
    d.add_heading("Bibliografía", 1)
    for b in ["Taylson, N. (2025). Elite Retail Transaction Dataset – UK [Dataset]. Kaggle. CC BY 4.0.",
              "IEEE (1998). IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.",
              "ISO (2019). ISO 22301:2019 Security and resilience — Business continuity management systems — Requirements.",
              "Kimball, R. y Ross, M. (2013). The Data Warehouse Toolkit (3.ª ed.). Wiley."]:
        d.add_paragraph(b, style="List Bullet")
    d.add_heading("Anexos", 1)
    for a in ["A. sql/: script original y mejoras", "B. datos/cargar_tps_oficial.py y etl/etl_elite_retail.py", "C. analisis/: resultados, gráficos y regresion_detalle.txt", "D. app/: sistema por roles"]:
        d.add_paragraph(a, style="List Bullet")
    anexo_ieee830(d); anexo_iso22301(d)
    d.save(f"{B}/informe/Informe_Elite_Retail_BORRADOR.docx")

def build_ppt():
    p = Presentation(); p.slide_width, p.slide_height = Inches(13.33), Inches(7.5)
    NAVY, BLUE, GREY = PRGB(0x1C, 0x19, 0x17), PRGB(0xB4, 0x53, 0x09), PRGB(0x57, 0x53, 0x4E)
    def base(title, kicker=None):
        s = p.slides.add_slide(p.slide_layouts[6])
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, p.slide_width, Inches(0.12)); bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
        if kicker:
            k = s.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.4)).text_frame; k.text = kicker.upper()
            k.paragraphs[0].font.size = PPt(12); k.paragraphs[0].font.color.rgb = BLUE; k.paragraphs[0].font.bold = True
        t = s.shapes.add_textbox(Inches(0.6), Inches(0.7), Inches(12), Inches(0.9)).text_frame; t.text = title
        t.paragraphs[0].font.size = PPt(30); t.paragraphs[0].font.bold = True; t.paragraphs[0].font.color.rgb = NAVY
        return s
    def bullets(s, items, x=0.6, w=6.0, y=1.8, size=18):
        tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(min(5, 7.2 - y))).text_frame; tf.word_wrap = True
        for i, b in enumerate(items):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); para.text = "▸  " + b; para.font.size = PPt(size); para.font.color.rgb = GREY; para.space_after = PPt(10)
    def big(s, vals, y=1.9):
        w = 12.1 / len(vals)
        for i, (v, l) in enumerate(vals):
            box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6 + i * w), Inches(y), Inches(w - 0.2), Inches(1.4))
            box.fill.solid(); box.fill.fore_color.rgb = PRGB(0xFA, 0xFA, 0xF9); box.line.color.rgb = PRGB(0xE7, 0xE5, 0xE4)
            tf = box.text_frame; tf.text = v; tf.paragraphs[0].font.size = PPt(30); tf.paragraphs[0].font.bold = True; tf.paragraphs[0].font.color.rgb = NAVY
            q = tf.add_paragraph(); q.text = l; q.font.size = PPt(12); q.font.color.rgb = GREY
    s = p.slides.add_slide(p.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, p.slide_width, p.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
    tf = s.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(3)).text_frame; tf.word_wrap = True; tf.text = "Elite Retail UK"
    tf.paragraphs[0].font.size = PPt(48); tf.paragraphs[0].font.bold = True; tf.paragraphs[0].font.color.rgb = PRGB(255, 255, 255)
    for t, sz in [("Sistema de soporte a decisiones con BI · enfoque de sistemas", 22), ("Soporte para la Toma de Decisiones · UAGRM · Ing. Jesús Bautista", 14), ("Integrantes: ________ · ________ · ________", 14)]:
        q = tf.add_paragraph(); q.text = t; q.font.size = PPt(sz); q.font.color.rgb = PRGB(0xD6, 0xD3, 0xD1)
    s = base("El caso Elite Retail UK", "Caso"); big(s, [("20", "tiendas"), ("2.000", "productos"), ("100.000", "clientes"), ("1 millón", "ventas 2025")])
    bullets(s, ["Datos: dataset oficial del caso (TPS de la empresa)", "El docente entrega un DW estrella en SQL Server… vacío y sin carga"], y=3.7, w=12)
    s = base("Diagnóstico con enfoque de sistemas", "Fase 1 · Problema"); bullets(s, ["DW vacío, sin carga (H1) ni verificación del origen (H2)", "Sin historia (H3) ni nivel diario (H4)",
        "Sin inventario (H5), devoluciones (H6) ni metas (H7)", "Datos personales expuestos (H8)", "Sin bitácora ni respaldo (H9) · sin requisitos (H10)"], w=6.2)
    s.shapes.add_picture(f"{I}/diag_ishikawa.png", Inches(6.6), Inches(2.0), width=Inches(6.4))
    s = base(f"El {Q['ventas_con_algun_problema_pct']} % de las ventas tiene datos inconsistentes", "Fase 1 · Problema"); big(s, [(f"{EMP['pct']} %", "ventas por empleado de otra tienda"), (f"{PB['Venta anterior al registro del cliente']['pct']} %", "venta antes del registro del cliente"), (f"{INA['productos']}", "productos inactivos vendidos"), (f(PB['Email repetido en otro cliente']['filas']), "clientes con email repetido")])
    bullets(s, ["Problema central: no hay información integrada y confiable para decidir", "No se puede medir a vendedores, tiendas ni el efecto de las decisiones"], y=3.7, w=12, size=20)
    s = base("Solución técnica automatizada", "Fase 2 · Datos y ETL"); bullets(s, ["ETL nocturno incremental: valida, marca con motivo, registra", "1 millón de ventas en ~33 s · 2.ª ejecución: 0 (no duplica)",
        "DW del docente + diario, inventario, devoluciones, metas, bitácora", "Requisitos: IEEE 830 · Continuidad: ISO 22301"], w=5.4); s.shapes.add_picture(f"{I}/diag_arquitectura.png", Inches(6.2), Inches(2.0), width=Inches(6.8))
    s = base("Un sistema por nivel de decisión", "Fase 6 · Solución BI"); bullets(s, [f"{r[0]} — {r[1]}" for r in ROLES], w=5.8, size=17); s.shapes.add_picture(f"{I}/app_gerente.jpg", Inches(6.6), Inches(1.8), width=Inches(6.3))
    s = base("Operativo y táctico", "Fase 6 · Solución BI"); s.shapes.add_picture(f"{I}/app_vendedor.jpg", Inches(0.6), Inches(1.8), width=Inches(6)); s.shapes.add_picture(f"{I}/app_compras.jpg", Inches(6.8), Inches(1.8), width=Inches(6))
    bullets(s, ["Vendedor: meta y clientes a contactar · Encargado: registra conteos y devoluciones → vuelven al DW · Compras: proveedores e inactivos"], y=5.8, w=12, size=16)
    s = base("Estadística: ¿qué explica las ventas?", "Fase 3 · Estadística"); big(s, [(f"p = {RT['p_m2']}", "m² no explica ventas"), (f"p = {RP['p']}", "precio no explica unidades"), (f"×{T['m2_max_min']}", "tamaño, mismas ventas")])
    s.shapes.add_picture(f"{G}/04_tamano_vs_ventas.png", Inches(0.6), Inches(3.5), height=Inches(3.8))
    bullets(s, [f"Regresión tiendas: R² {RT['r2']}, solo influye el mes", "Las tiendas grandes no rinden más", "Precios fijados sin relación con la demanda"], x=7.2, y=3.6, w=5.6)
    s = base("Clientes y finanzas", "Fase 4 · Marketing"); s.shapes.add_picture(f"{G}/06_rfm.png", Inches(0.6), Inches(1.8), width=Inches(6.2))
    bullets(s, ["Fidelidad: ~£ 86 mil por cliente en todos los niveles", f"{f(seg['En riesgo (eran buenos)']['clientes'])} clientes en riesgo", f"Margen {K['margen_pct']} %; {MR['bajo_60']} productos < 60 %", f"Costos +10 % → −£ {f(S['perdida'])}"], x=7.1, w=5.8)
    s = base("Optimización del presupuesto", "Fase 5 · Optimización"); big(s, [(f"£ {f(O['margen_neto_optimo'])}", "margen neto óptimo"), (f"£ {f(O['margen_neto_uniforme'])}", "reparto igual")])
    bullets(s, ["Programación lineal (equivalente a Solver)", "Priorizar: " + ", ".join(r["categoria"] for r in O["reparto"] if r["presupuesto"] > 25000), "Supuesto declarado: 1 £ de promoción = 2 £ de ventas"], y=3.6, w=12)
    AL = R["alternativas"]["tabla"]
    s = base("Evaluación de alternativas", "Fase 4 · Finanzas"); s.shapes.add_picture(f"{G}/07_alternativas.png", Inches(0.6), Inches(1.8), width=Inches(7))
    bullets(s, [f"Mejor: {AL[0]['alternativa']} (puntaje {AL[0]['puntaje']})", "Puntaje = 50 % ROI + 25 % riesgo + 25 % facilidad", f"CLV £ {f(R['fin_mkt']['clv'])} · retención {R['fin_mkt']['retencion_pct']} %"], x=7.8, w=5.1, size=16)
    s = base("Recomendaciones", "Recomendaciones"); bullets(s, ["Validar en caja empleado + tienda + producto activo", "Revisar tiendas grandes con baja venta por m²", "Rediseñar el programa de fidelidad",
        "Consolidar proveedores; depurar catálogo y clientes", "Piloto de 3 meses midiendo con el DW"], w=12, size=22)
    lst = p.slides._sldIdLst; ids = list(lst)
    for e in ids: lst.remove(e)
    for i in [0, 1, 2, 3, 4, 7, 8, 10, 9, 5, 6, 11]: lst.append(ids[i])   # orden de las 6 fases de la plantilla
    p.save(f"{B}/informe/Presentacion_Elite_Retail_BORRADOR.pptx")

def build_guia():
    d = Document(); d.add_heading("Guía de defensa · Elite Retail UK", 0)
    d.add_paragraph("Fórmula para cualquier pregunta: evidencia (archivo o dato) → problema → solución → cómo se mide.")
    d.add_heading("Guion de 2 minutos", 1)
    for g in ["Caso (20 s): Elite Retail UK, 20 tiendas, 2.000 productos, 100 mil clientes; el ingeniero dio el diseño del DW y el dataset oficial de ventas 2025.",
              f"Problema (30 s): el DW estaba vacío y sin carga, y el TPS acepta datos inconsistentes: el {EMP['pct']} % de las ventas las registra personal de otra tienda, se venden productos inactivos y hay clientes duplicados. Así no se puede medir ni decidir.",
              "Solución (40 s): ETL nocturno automático con control de calidad → DW mejorado → sistema por rol: vendedor, encargado, compras, gerente y administrador. El encargado registra inventario y devoluciones que vuelven al DW.",
              f"Resultados (20 s): el tamaño de la tienda no explica las ventas (p = {RT['p_m2']}), el precio tampoco (p = {RP['p']}), la fidelidad no cambia el gasto; {f(seg['En riesgo (eran buenos)']['clientes'])} clientes en riesgo.",
              "Pedido (10 s): corregir la captura en caja y un piloto de 3 meses midiendo con el DW."]:
        d.add_paragraph(g, style="List Number")
    d.add_heading("Preguntas probables", 1)
    qa = [("¿De dónde salen los datos?", "Del dataset oficial del caso que envió el docente (Kaggle, Elite Retail Transaction Dataset – UK): es el TPS de la empresa con 1 millón de ventas de 2025. Solo las metas son supuestas."),
          ("¿Rechazaron filas?", "No hubo filas inválidas (cantidad o referencias). Pero 1,2 millones de advertencias: se cargan marcadas para no perder ventas y se reportan para corregir el origen."),
          ("¿Qué es un DW y en qué se diferencia del TPS?", "El TPS registra operaciones del día; el DW integra y guarda historia para analizar."),
          ("¿Hechos y dimensiones?", "Hecho = lo que se mide (venta: cantidad, precio, costo, margen). Dimensiones = desde dónde se mira (tiempo, tienda, producto, cliente, empleado, proveedor, método de pago)."),
          ("¿Qué está automatizado?", "La carga nocturna: extrae, valida, carga solo lo nuevo y deja registro. El admin puede ejecutarla manualmente."),
          ("¿Qué dice la regresión 1?", f"Que el tamaño de la tienda no explica sus ventas (p = {RT['p_m2']}); el R² {RT['r2']} viene solo del mes. Las tiendas grandes desaprovechan espacio."),
          ("¿Y la del precio?", f"Elasticidad {RP['elasticidad']}, p = {RP['p']}: el precio no explica cuánto se vende. Antes de tocar precios hay que probar y medir."),
          ("¿Por qué casi nada sale significativo?", "Porque todo rinde igual: tiendas, niveles de fidelidad y métodos de pago. Eso mismo es un hallazgo: no hay gestión diferenciada y los datos no permiten atribuir resultados."),
          ("¿Cuál es la mejor decisión y por qué?", f"«{R['alternativas']['tabla'][0]['alternativa']}»: matriz multicriterio (50 % ROI, 25 % riesgo, 25 % facilidad). Además corrige la causa raíz: sin datos confiables no se puede medir ninguna otra decisión."),
          ("¿Qué es el CLV?", f"Valor de vida del cliente: gasto anual × margen × años que se espera que siga comprando. Aquí ≈ £ {f(R['fin_mkt']['clv'])}."),
          ("¿Qué norma siguieron para los requisitos y la continuidad?", "IEEE 830 para la especificación de requisitos (Anexo A, cada requisito con prioridad y cómo se verifica) e ISO 22301 para continuidad (Anexo B: BIA, riesgos, RTO/RPO, recuperación y pruebas)."),
          ("¿Por qué roles?", "Porque las decisiones son distintas por nivel: operativo (vendedor, encargado), táctico (compras), estratégico (gerente)."),
          ("¿Para qué IEEE 830?", "Para documentar requisitos funcionales y no funcionales antes de construir."),
          ("¿Para qué ISO 22301?", "Continuidad: bitácora, respaldo diario, ETL idempotente, recuperación en menos de 4 h."),
          ("¿Enfoque de sistemas?", "Entradas (ventas, conteos), procesos (ETL, análisis), salidas (tableros, decisiones) y retroalimentación (lo registrado en tienda vuelve al DW)."),
          ("¿Limitaciones?", "El dataset es sintético (muy uniforme), no trae metas ni el precio cobrado; se valida con un piloto en la empresa.")]
    for q, a in qa:
        d.add_paragraph(q).runs[0].bold = True; d.add_paragraph(a)
    d.add_heading("Antes de exponer", 1)
    for x in ["Abrir Docker Desktop (contenedor elite_mssql encendido).", "Iniciar la app: .venv/bin/python app/servidor.py y abrir http://localhost:8800.",
              "Demo sugerida: Gerente (resumen y calidad de datos) → Vendedor → Encargado (registrar un conteo) → Admin (ejecutar carga y ver la bitácora)."]:
        d.add_paragraph(x, style="List Bullet")
    d.save(f"{B}/informe/Guia_Defensa.docx")

build_informe(); build_ppt(); build_guia(); print("documentos generados")
