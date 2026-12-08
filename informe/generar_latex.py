"""Genera y compila el informe LaTeX de Elite Retail UK desde resultados.json."""
import json
import os
import re
import shutil
import subprocess
import sys

import figuras_tikz as FT

TIKZ = r"""\begin{figure}[H]\centering
\begin{tikzpicture}[font=\small, >=stealth,
  comp/.style={draw=acento, line width=0.9pt, fill=crema!45, rounded corners=4pt, align=center, minimum width=4.4cm, minimum height=1.7cm, inner sep=5pt},
  dial/.style={draw=tinta, line width=0.9pt, fill=gray!8, rounded corners=4pt, align=center, minimum width=13.6cm, minimum height=1.4cm},
  usu/.style={draw=oscuro, line width=0.9pt, fill=oscuro, text=white, rounded corners=4pt, align=center, minimum width=5cm, minimum height=1.2cm},
  flecha/.style={->, line width=0.9pt, color=tinta!80}]
\node[comp] (db) at (-4.6,0) {\textbf{Base de datos}\\[1pt]{\footnotesize\color{oscuro}DBMS}\\[3pt]{\footnotesize Data Warehouse en estrella}\\{\footnotesize ETL con control de calidad}};
\node[comp] (mb) at (0,0) {\textbf{Base de modelos}\\[1pt]{\footnotesize\color{oscuro}MBMS}\\[3pt]{\footnotesize regresiones y RFM}\\{\footnotesize finanzas y optimización}};
\node[comp] (kb) at (4.6,0) {\textbf{Base de conocimiento}\\[1pt]{\footnotesize\color{oscuro}Power}\\[3pt]{\footnotesize UMA con herramientas}\\{\footnotesize restringidas por rol}};
\node[dial] (ui) at (0,-2.5) {\textbf{Interfaz de diálogo} {\footnotesize\color{oscuro}(DGMS)}\\[3pt]{\footnotesize web por rol \quad·\quad aplicación para iPhone \quad·\quad UMA}};
\node[usu] (us) at (0,-4.6) {\textbf{Quien decide}\\[2pt]{\footnotesize gerente \;·\; compras \;·\; administrador}};
\draw[flecha] (db.south) -- (db.south |- ui.north);
\draw[flecha] (mb.south) -- (ui.north);
\draw[flecha] (kb.south) -- (kb.south |- ui.north);
\draw[<->, line width=0.9pt, color=tinta!80] (ui.south) -- (us.north);
\end{tikzpicture}
\caption{CAPT}\end{figure}"""

B = os.path.dirname(os.path.abspath(__file__)) + "/.."
OUT = f"{B}/informe/latex"
os.makedirs(f"{OUT}/img", exist_ok=True)
R = json.load(open(f"{B}/analisis/resultados.json", encoding="utf-8"))
for carpeta in (f"{B}/informe/img", f"{B}/analisis/graficos"):
    for nombre in os.listdir(carpeta):
        shutil.copy(f"{carpeta}/{nombre}", f"{OUT}/img/{nombre}")

K = R["kpis"]
Q = R["calidad"]
T = R["tiendas"]
FM = R["fin_mkt"]
AL = R["alternativas"]
O = R["optimizacion"]
REG = R["reg_detalle"]
COSTO_BASE = K["ventas"] - K["margen"]


def filas_dw(nombre):
    return next(x["filas"] for x in R["dw_filas"] if x["tabla"] == nombre)


NOMBRES_VARIABLES = {
    "Intercept": "Constante",
    "C(tipo)[T.Online Warehouse]": "Tipo: Online Warehouse",
    "C(tipo)[T.Supermarket]": "Tipo: Supermarket",
    "C(region)[T.East]": "Región: Este",
    "C(region)[T.North]": "Región: Norte",
    "C(region)[T.South]": "Región: Sur",
    "C(region)[T.West]": "Región: Oeste",
    "m2_miles": "Superficie (miles de m²)",
    "lp": "log(precio)",
    "C(dia)[T.Monday]": "Lunes",
    "C(dia)[T.Saturday]": "Sábado",
    "C(dia)[T.Sunday]": "Domingo",
    "C(dia)[T.Thursday]": "Jueves",
    "C(dia)[T.Tuesday]": "Martes",
    "C(dia)[T.Wednesday]": "Miércoles",
}


def nombre_variable(nombre):
    return NOMBRES_VARIABLES.get(nombre, nombre)


def formato(n, decimales=0):
    if n is None:
        return "No aplica"
    n = 0 if isinstance(n, float) and n == 0 else n
    s = f"{n:,.{decimales}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def entero(n):
    return formato(n, 0)


def decimal(n, d=2):
    return formato(n, d)


def porcentaje(n, d=1):
    return f"{formato(n, d)} %"


def dinero(n, d=0):
    return f"£ {formato(n, d)}"


def e(x):
    r"""Escapa texto y conserva segmentos matemáticos delimitados por \( y \)."""
    texto = str(x)
    partes = re.split(r"(\\\(.*?\\\))", texto)
    salida = []
    for parte in partes:
        if parte.startswith(r"\(") and parte.endswith(r"\)"):
            salida.append(re.sub(r"(\d),(\d)", r"\1{,}\2", parte))
            continue
        for a, b in [
            ("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
            ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
            ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
            ("^", r"\^{}"),
        ]:
            parte = parte.replace(a, b)
        salida.append(parte)
    return "".join(salida)


L = []


def w(*textos):
    L.extend(textos)


def cap(n, titulo):
    if n == 0:
        w(rf"\chapter[{titulo.upper()}]{{{titulo}}}")
    else:
        w(rf"\{'sub' * (n - 1)}section{{{titulo}}}")


def p(texto):
    w(e(texto), "")


def items(elementos, entorno="itemize"):
    w(rf"\begin{{{entorno}}}", *[rf"\item {e(x)}" for x in elementos], rf"\end{{{entorno}}}")


def fig(imagen, leyenda, ancho=0.9):
    w(r"\begin{figure}[H]\centering", rf"\includegraphics[width={ancho}\linewidth]{{{imagen}}}",
      rf"\caption{{{e(leyenda)}}}", r"\end{figure}")


def tabla(columnas, filas, spec=None, leyenda=None, tamano=r"\small"):
    """Tabla tabularx; spec permite anchos fijos para contenido estadístico."""
    spec = spec or "".join("X" for _ in columnas)
    w(r"\begin{table}[H]\centering" + tamano)
    if leyenda:
        w(rf"\caption{{{e(leyenda)}}}")
    w(r"\setlength{\tabcolsep}{4pt}", rf"\begin{{tabularx}}{{\linewidth}}{{{spec}}}", r"\toprule")
    w(" & ".join(rf"\textbf{{{e(c)}}}" for c in columnas) + r" \\", r"\midrule")
    for fila in filas:
        w(" & ".join(e(x) for x in fila) + r" \\")
    w(r"\bottomrule", r"\end{tabularx}", r"\end{table}")


def ec(formula):
    w(r"\[", re.sub(r"(\d),(\d)", r"\1{,}\2", formula), r"\]", "")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_latex import preambulo, portada

w(
    preambulo(),
    portada("Elite Retail UK: sistema de soporte a decisiones con inteligencia de negocios", "Informe del Proyecto Integrador"),
    r"\tableofcontents\listoffigures\listoftables",
)

# Resumen ejecutivo
w(r"\chapter*{Resumen ejecutivo}\addcontentsline{toc}{chapter}{RESUMEN EJECUTIVO}")
p(
    f"Elite Retail UK dispone de {entero(K['transacciones'])} transacciones por {dinero(K['ventas'])}, correspondientes a {entero(K['clientes'])} clientes y {entero(K['productos'])} productos. "
    f"El diagnóstico revela que el {porcentaje(Q['ventas_con_algun_problema_pct'])} de las ventas presenta al menos una alerta. El problema no es la ausencia de datos, sino que la organización no contaba con una cadena común para integrarlos, evaluar su calidad, convertirlos en evidencia y seguir el resultado de una decisión."
)
p(
    "La solución sigue las seis fases de la plantilla del proyecto, con el enfoque dimensional de Kimball para el Data Warehouse y CRISP-DM como guía del análisis de datos. El ETL integra las fuentes, separa rechazos de advertencias y deja bitácora; el Data Warehouse organiza los hechos y dimensiones; y los análisis estadísticos, financieros, de marketing y optimización convierten los datos en alternativas comparables."
)
p(
    rf"El análisis registra un margen bruto de {porcentaje(K['margen_pct'])}, una asociación venta-margen de \(r={decimal(R['correlacion']['venta']['margen'])}\) y ausencia de evidencia individual para usar la superficie como criterio de expansión, con \(p={decimal(R['regresion_tiendas']['p_m2'], 4)}\). "
    f"En promoción, la asignación optimizada produce {dinero(O['margen_neto_optimo'])}, frente a {dinero(O['margen_neto_uniforme'])} con reparto uniforme."
)
p(
    f"La evaluación actualizada prioriza «{AL['tabla'][0]['alternativa']}»: inversión de {dinero(AL['tabla'][0]['inversion'])}, VAN de {dinero(AL['tabla'][0]['van'])}, TIR de {porcentaje(AL['tabla'][0]['tir_pct'])} y recuperación en {decimal(AL['tabla'][0]['payback_anios'], 1)} años. "
    f"«{AL['tabla'][1]['alternativa']}» obtiene un VAN mayor, {dinero(AL['tabla'][1]['van'])}, pero queda en segundo lugar al combinarse el retorno normalizado con riesgo y facilidad. La optimización de cartera, con un techo de inversión de {dinero(R['cartera']['techo'])}, recomienda financiar ambas: invierten {dinero(R['cartera']['inversion_total'])} y suman un VAN de {dinero(R['cartera']['van_total'])}. La reactivación se ejecuta primero como piloto medido, con responsable, indicador, meta y plazo registrados en el sistema."
)

# 1 Introducción
cap(0, "Introducción")
cap(1, "Presentación del caso")
p(
    f"Elite Retail UK es una cadena minorista del Reino Unido con {entero(filas_dw('dim_tienda'))} tiendas, {entero(K['productos'])} productos, {entero(R['proveedores']['n'])} proveedores y {entero(K['clientes'])} clientes con compras. "
    f"Durante 2025 registró {entero(filas_dw('fact_ventas'))} líneas de venta por un total de {dinero(K['ventas'])}. La empresa guarda su operación en sistemas transaccionales separados (ventas, clientes, catálogo, proveedores, tiendas y personal), pero no cuenta con una forma común de integrar esos datos, comprobar su calidad y convertirlos en información para decidir."
)
p(
    "El caso entrega tres materiales: la plantilla del Proyecto Integrador, que define las seis fases del trabajo; el script de un Data Warehouse en SQL Server, que sirve como punto de partida del modelo de datos; y el conjunto de datos oficial Elite Retail Transaction Dataset – UK (Kaggle, CC BY 4.0), que representa la operación de la empresa. El proyecto no toma estos materiales como terminados: los revisa, detecta lo que les falta y construye el proceso completo que va desde la transacción hasta la decisión."
)
p(
    "Visto con enfoque de sistemas, la solución recibe como entradas los registros operativos y las reglas de calidad; los procesa mediante la integración, el Data Warehouse, el análisis estadístico, la evaluación de alternativas y la optimización; y entrega como salidas indicadores, alertas, segmentos de clientes, escenarios y alternativas evaluadas para cada rol. La retroalimentación cierra el ciclo: cada decisión se registra con un responsable y una meta, y sus mediciones vuelven al sistema para comprobar si funcionó."
)
cap(1, "Alcance")
p(
    "El proyecto abarca la integración de las fuentes del caso, la construcción del Data Warehouse, el análisis estadístico y la modelización empresarial, la evaluación financiera y de marketing, la optimización de recursos y la presentación de resultados mediante tableros web por rol, una aplicación para iPhone, un asistente de consultas (UMA) y un registro de seguimiento de decisiones."
)
p(
    "Quedan fuera del alcance la cuota de mercado frente a competidores, porque el conjunto de datos no contiene ventas externas, y la ejecución real de las iniciativas en la empresa. Además, las relaciones estadísticas no se presentan como causas y los flujos financieros se basan en supuestos declarados, no en resultados observados; por eso toda recomendación se plantea como un piloto que debe medirse."
)

# 2 Marco teórico
cap(0, "Marco teórico")
cap(1, "Sistemas de soporte a la toma de decisiones")
p(
    "Un sistema de soporte a decisiones (DSS) combina datos, modelos y una interfaz para apoyar problemas semiestructurados. No reemplaza al directivo: reduce la incertidumbre, deja visibles los supuestos y permite comparar alternativas antes de actuar."
)
p("Herbert Simon divide el proceso de decisión en cuatro fases: inteligencia, en la que se reconoce y delimita el problema; diseño, en la que se formulan alternativas; elección, en la que se compara y selecciona; e implementación, en la que se ejecuta y se evalúa el resultado. Las fases del proyecto siguen ese mismo orden, como muestra la figura.")
w(FT.simon("Fases de la decisión según Simon y fases del proyecto que las cubren"))
p(
    "Gorry y Scott Morton cruzan el nivel de la decisión con su grado de estructura. Un DSS es útil en la zona semiestructurada: hay datos y modelos, pero sigue haciendo falta criterio."
)
tabla(
    ["Nivel", "Estructurada", "Semiestructurada", "No estructurada"],
    [
        ("Operativo", "Registrar una venta o una carga repetible.", "Resolver una excepción de calidad.", "Atender una situación operativa inédita."),
        ("Táctico", "Reponer según una regla definida.", "Asignar promociones y negociar proveedores (este DSS).", "Rediseñar un proceso entre áreas."),
        ("Estratégico", "Revisar KPIs con una definición estable.", "Priorizar inversiones y segmentos (este DSS).", "Cerrar una tienda o cambiar el modelo comercial."),
    ],
    r">{\raggedright\arraybackslash}p{2.2cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X",
    "Matriz de Gorry y Scott Morton aplicada a Elite Retail",
    tamano=r"\scriptsize",
)
p(
    "Sprague describe un DSS con tres componentes: base de datos, base de modelos e interfaz de diálogo. Según la clasificación de Power, esta solución es un DSS orientado a datos (KPIs desde el Data Warehouse) y a modelos (regresión, escenarios, VAN y optimización), con un componente de conocimiento (UMA)."
)
w(TIKZ.replace("CAPT", "Componentes de un DSS (Sprague) y su implementación en Elite Retail"))
cap(1, "Inteligencia de negocios y Data Warehouse")
p(
    "La inteligencia de negocios es el conjunto de procesos y herramientas que transforma los datos operativos de una empresa en información consistente para la gestión. Su pieza central es el Data Warehouse, que según Inmon es un almacén temático, integrado, histórico y no volátil: reúne en un solo lugar datos que en la operación están dispersos y los conserva de forma estable para la consulta."
)
p(
    "Kimball propone construir el Data Warehouse con modelos dimensionales en estrella. El método comienza eligiendo un proceso de negocio y declarando su grano, es decir, qué representa exactamente una fila de la tabla de hechos. Luego se definen las dimensiones, que describen el contexto de cada hecho (quién, qué, dónde, cuándo y cómo), y los hechos, que son las medidas numéricas que se suman o promedian. El grano es la decisión más importante: si no se respeta, los indicadores mezclan niveles de detalle y dejan de ser comparables."
)
cap(1, "Análisis estadístico y modelización empresarial")
p(
    r"El análisis estadístico permite pasar de la descripción a la evidencia. La correlación mide si dos variables se mueven juntas; el análisis de varianza (ANOVA) compara el promedio de varios grupos; y la regresión lineal estima el efecto de cada variable manteniendo constantes las demás. Un valor \(p\) bajo indica que un efecto probablemente no se debe al azar, pero no dice si es grande o importante para el negocio; por eso se interpreta junto con el coeficiente de determinación \(R^2\) y el tamaño del efecto. Además, que dos variables estén relacionadas no prueba que una cause la otra."
)
p(
    "La modelización empresarial traduce esos resultados en variables que la empresa puede controlar, como el precio o el costo, y en escenarios que muestran cómo cambiaría el resultado si cambian los supuestos. En marketing, el análisis RFM agrupa a los clientes según la recencia, la frecuencia y el monto de sus compras, y el valor de vida del cliente (CLV) estima el margen que un cliente aporta durante su relación con la empresa, lo que ayuda a fijar cuánto conviene invertir en retenerlo."
)
cap(1, "Evaluación financiera, marketing y optimización")
p(
    r"Para comparar inversiones se usan tres indicadores complementarios. El valor actual neto (VAN) descuenta los flujos futuros a una tasa que representa el costo de oportunidad; una inversión crea valor si \(VAN>0\). La tasa interna de retorno (TIR) es la tasa que hace el VAN igual a cero, y conviene cuando supera la tasa de descuento. El periodo de recuperación (payback) indica en cuánto tiempo se recupera la inversión, aunque no reemplaza al VAN porque ignora lo que ocurre después."
)
p(
    "La concentración de las ventas se mide con el índice de Herfindahl-Hirschman (HHI), que suma los cuadrados de las participaciones: cuanto más alto, más dependen las ventas de pocos grupos. Por último, la programación lineal y la programación entera buscan la mejor asignación posible de recursos limitados: definen un objetivo que se quiere maximizar y las restricciones que no se pueden superar, y entregan la solución óptima bajo esos supuestos."
)

# 3 Metodología
cap(0, "Metodología")
p(
    "El trabajo sigue las seis fases definidas en la plantilla del Proyecto Integrador, desde la identificación del problema hasta la solución de inteligencia de negocios. Dentro de ese recorrido se aplicaron dos métodos reconocidos: Kimball, para diseñar y construir el Data Warehouse, y CRISP-DM, para ordenar el análisis de los datos."
)
cap(1, "Kimball")
p(
    "El script del Data Warehouse entregado por el caso ya estaba planteado con el enfoque de Kimball: una tabla de hechos de ventas rodeada de dimensiones, cada una con una clave sustituta numérica generada por el propio Data Warehouse (columnas terminadas en _key, de tipo IDENTITY), independiente de los códigos de los sistemas de origen. El proyecto respetó ese diseño y lo completó siguiendo los mismos pasos del método."
)
p(
    "El proceso de negocio elegido fue la venta; el grano, una línea de venta, es decir, un producto dentro de una transacción; las dimensiones, tiempo, cliente, producto, proveedor, tienda, empleado y método de pago; y los hechos, la cantidad, el precio, el costo, la venta y el margen bruto. Sobre esa base se agregaron, en un script aparte, los hechos de inventario, devoluciones y metas, que comparten las dimensiones de tiempo, producto y tienda (dimensiones conformadas). La evidencia de cada paso se presenta en la Fase 2: la matriz de bus, el modelo estrella con sus claves y la cantidad de filas cargadas en cada tabla."
)
cap(1, "CRISP-DM")
p(
    "CRISP-DM se utilizó como ciclo analítico, no como una secuencia rígida. Cada fase produce evidencia que puede obligar a volver a una anterior: un diagnóstico de calidad modifica la preparación; un residuo anómalo modifica el modelo; y una recomendación imposible de medir obliga a redefinir el objetivo de negocio."
)
tabla(
    ["Fase CRISP-DM", "Aplicación en el proyecto", "Fase del informe"],
    [
        ("Comprensión del negocio", "Problema, objetivos, decisiones y KPIs.", "Fase 1"),
        ("Comprensión de los datos", "Fuentes, calidad, distribución y grano.", "Fases 1 y 2"),
        ("Preparación de los datos", "Validación, ETL, dimensiones, hechos y conciliación.", "Fase 2"),
        ("Modelado", "ANOVA, regresiones, RFM, escenarios y programación lineal.", "Fases 3 y 5"),
        ("Evaluación", "Diagnósticos, VAN, TIR, payback, riesgo y facilidad.", "Fases 3 y 4"),
        ("Despliegue", "Tableros, iPhone, UMA y seguimiento de decisiones.", "Fase 6"),
    ],
    r">{\raggedright\arraybackslash}p{3cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{3cm}",
    "Relación entre CRISP-DM y las fases del informe",
)

cap(0, "FASE 1. Identificación del problema empresarial")
p("Materia que aporta: Proyecto Integrador I. Esta fase define qué problema se resuelve, con qué objetivo, qué información necesitan los decisores y con qué indicadores se medirá.")
cap(1, "Identificación del problema u oportunidad.")
cap(2, "Diagnóstico del Data Warehouse")
p(
    "El script entregado por el caso (DW_Elite_Retail_Destino) define un modelo estrella con siete dimensiones y un hecho de ventas, pero llega vacío: no trae ningún proceso de carga. Al revisarlo se identificaron cuatro carencias: no existe un ETL que lleve los datos de las fuentes al Data Warehouse; no hay bitácora que registre cuándo y cuánto se cargó; no hay dónde dejar las filas con problemas, por lo que un error simplemente desaparecería o contaminaría los totales; y no hay hechos para inventario, devoluciones ni metas, aunque la empresa necesita medirlos."
)
p(
    "Además, el hecho de ventas no guarda la fecha exacta de la venta (solo el mes), lo que impide analizar por día de la semana. Por eso el proyecto conservó el diseño original y le agregó, en un script aparte, la fecha de venta, la bitácora, la tabla de rechazos y los hechos complementarios. Así el Data Warehouse puede responder preguntas de gestión con trazabilidad."
)
cap(2, "Diagnóstico de los datos")
tabla(
    ["Origen", "Problema", "Tratamiento", "Filas", "Proporción"],
    [(x["tabla"], x["motivo"], x["accion"], entero(x["filas"]), porcentaje(x["pct"])) for x in Q["problemas"]],
    r">{\raggedright\arraybackslash}p{2.1cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{2.7cm}rr",
    "Alertas observadas en las fuentes",
)
p(
    f"En conjunto, el {porcentaje(Q['ventas_con_algun_problema_pct'])} de las ventas tiene al menos una alerta. Las advertencias se conservan para no alterar los totales; los registros imposibles se separan como rechazos."
)
w(FT.ishikawa("Diagrama de Ishikawa con las causas del problema central"))
cap(2, "Problema central")
p(
    "Elite Retail UK no dispone de una cadena confiable y trazable que convierta sus datos operativos en indicadores, modelos y seguimiento de decisiones. Esto limita la comparación entre alternativas y la verificación posterior de resultados."
)
cap(2, "Oportunidad")
p(
    "La oportunidad consiste en integrar las fuentes en un Data Warehouse, aplicar controles explícitos de calidad y vincular el análisis con tableros y un registro de decisiones. Así, una alerta deja de ser un dato oculto y se convierte en una condición gestionable."
)

cap(1, "Objetivo del proyecto.")
cap(2, "Objetivo general")
p(
    "Desarrollar una solución de inteligencia de negocios que integre los datos de Elite Retail UK, produzca análisis verificables y apoye la selección, ejecución y seguimiento de decisiones."
)
cap(2, "Objetivos específicos")
items([
    "Integrar y depurar las fuentes mediante un ETL incremental y auditable.",
    "Organizar el Data Warehouse con un grano y claves consistentes.",
    "Definir KPIs y analizar relaciones, diferencias y patrones con métodos estadísticos.",
    "Comparar escenarios y alternativas con criterios financieros y de marketing.",
    "Optimizar la asignación del presupuesto de promoción bajo restricciones.",
    "Presentar resultados por rol y registrar el seguimiento de las decisiones.",
], "enumerate")

cap(1, "Requerimientos de información.")
tabla(
    ["Decisión", "Pregunta", "Indicador", "Grano", "Frecuencia", "Fuente"],
    [
        ("Desempeño comercial", "¿Cómo evolucionan las ventas?", "Ventas y crecimiento", "Mes", "Mensual", "Ventas TPS"),
        ("Rentabilidad", "¿Cuánto margen genera la operación?", "Margen bruto", "Línea de venta", "Mensual", "Ventas TPS"),
        ("Tiendas", "¿Qué local usa mejor su espacio?", "Ventas por m²", "Tienda", "Mensual", "Tiendas y ventas"),
        ("Clientes", "¿Qué segmentos requieren acción?", "RFM y CLV", "Cliente", "Mensual", "Clientes y ventas"),
        ("Compras", "¿Dónde existe concentración?", "Participación y HHI", "Proveedor", "Mensual", "Proveedores y ventas"),
        ("Promoción", "¿Cómo asignar el presupuesto?", "Margen neto", "Categoría", "Por campaña", "Categorías y ventas"),
    ],
    r">{\raggedright\arraybackslash}p{1.8cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{2cm}>{\raggedright\arraybackslash}p{1.5cm}>{\raggedright\arraybackslash}p{1.5cm}>{\raggedright\arraybackslash}p{2cm}",
    "Requerimientos de información para decisiones",
    tamano=r"\scriptsize",
)
p(
    "La tabla se lee de izquierda a derecha: cada decisión se traduce en una pregunta; la pregunta se responde con un indicador; y el grano, la frecuencia y la fuente definen cómo producirlo sin mezclar niveles de detalle."
)

cap(1, "Definición de indicadores clave (KPIs).")
tabla(
    ["KPI", "Definición", "Valor observado"],
    [
        ("Ventas", r"\(\sum (q_i p_i)\)", dinero(K["ventas"])),
        ("Margen bruto", r"\(\sum q_i(p_i-c_i)\)", dinero(K["margen"])),
        ("Margen porcentual", r"\(100\,M/V\)", porcentaje(K["margen_pct"])),
        ("Ticket promedio", r"\(V/N\)", dinero(K["ticket_promedio"], 2)),
        ("Ventas por empleado", r"\(V/E\)", dinero(FM["ventas_por_empleado"])),
        ("Ventas por m²", r"\(V/A\)", dinero(FM["ventas_por_m2"])),
        ("Retención", r"\(100\,(1-\text{abandono})\)", porcentaje(FM["retencion_pct"])),
        ("CLV", r"\(\text{gasto anual}\times\text{margen}\times\text{vida esperada}\)", dinero(FM["clv"])),
    ],
    r">{\raggedright\arraybackslash}p{3.1cm}>{\raggedright\arraybackslash}X>{\raggedleft\arraybackslash}p{3.2cm}",
    "Indicadores clave",
)
p(
    r"En las fórmulas, \(q_i\), \(p_i\) y \(c_i\) son la cantidad, el precio y el costo unitario de la línea de venta \(i\); \(V\) son las ventas totales, \(M\) el margen bruto, \(N\) el número de transacciones, \(E\) el número de empleados y \(A\) la superficie total de las tiendas en m². Cada KPI responde a una fila de la tabla de requerimientos: ventas y margen a desempeño y rentabilidad, ventas por m² a tiendas, y retención y CLV a clientes."
)

# 5 Fase 2
cap(0, "FASE 2. Construcción y organización de los datos")
p("Materia que aporta: Data Warehousing. Esta fase identifica las fuentes, las integra y limpia, y construye el Data Warehouse que alimenta todo el análisis posterior.")
cap(1, "Identificación de fuentes de datos.")
tabla(
    ["Fuente", "Contenido", "Uso"],
    [
        ("sales_raw_oltp", "Transacciones y líneas de venta", "Hecho de ventas y métricas"),
        ("customers_master", "Datos y nivel de fidelidad", "Dimensión cliente y RFM"),
        ("products_catalog", "Producto, estado y categoría", "Dimensión producto"),
        ("supplier_directory", "Proveedor y ubicación", "Dimensión proveedor"),
        ("store_locations", "Tienda, región, tipo y superficie", "Dimensión tienda"),
        ("staff_records", "Empleado y cargo", "Dimensión empleado"),
    ],
    r">{\raggedright\arraybackslash}p{3.1cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{4.2cm}",
    "Fuentes operativas principales",
)
p(f"La procedencia declarada en los resultados es: {R['fuente']}.")

cap(1, "Integración y limpieza de datos.")
p(
    "El proceso de etl/etl_elite_retail.py carga primero las dimensiones. Usa MERGE para actualizar atributos existentes e insertar miembros nuevos en cliente, producto, proveedor, tienda, empleado y método de pago. La dimensión tiempo se completa con los periodos que aún no existen; después se cargan los hechos y se aplica MERGE a fact_metas."
)
items([
    "Extracción incremental: selecciona únicamente transacciones posteriores al último identificador cargado.",
    "Rechazo: una fila imposible no entra al hecho y se registra en etl_rechazos con la acción RECHAZADA.",
    "Advertencia: una fila sospechosa pero utilizable entra al hecho y también queda en etl_rechazos con la acción ADVERTENCIA.",
    "Trazabilidad: la bitácora conserva el estado y las cantidades procesadas de cada ejecución.",
    "Idempotencia: las claves de origen y las comprobaciones de existencia evitan duplicar hechos.",
])
p(
    "Esta separación es importante: eliminar toda fila advertida sesgaría ventas y margen, mientras cargar una fila imposible rompería la integridad del modelo."
)

cap(1, "Diseño del modelo de datos.")
p("El grano de fact_ventas es una línea de venta por transacción y producto. Todas las medidas deben interpretarse en ese nivel antes de agregarse.")
tabla(
    ["Proceso", "Tiempo", "Cliente", "Producto", "Proveedor", "Tienda", "Empleado", "Pago"],
    [
        ("Ventas", "X", "X", "X", "X", "X", "X", "X"),
        ("Inventario", "X", "", "X", "", "X", "", ""),
        ("Devoluciones", "X", "", "X", "", "X", "", ""),
        ("Metas", "X", "", "", "", "X", "", ""),
    ],
    r">{\raggedright\arraybackslash}p{2.3cm}ccccccc",
    "Matriz de bus del Data Warehouse",
)
w(FT.estrella_completa("Modelo estrella de ventas: atributos, claves primarias (PK), foráneas (FK) y cardinalidad 1:N"))
tabla(
    ["Dimensión", "Descripción"],
    [
        ("dim_tiempo", "Mes, nombre del mes, semestre y año."),
        ("dim_cliente", "Cliente, ubicación y nivel de fidelidad."),
        ("dim_producto", "Producto, categoría, marca, estado y atributos."),
        ("dim_proveedor", "Proveedor, país y condiciones comerciales."),
        ("dim_tienda", "Tienda, región, tipo, responsable y superficie."),
        ("dim_empleado", "Empleado, cargo, fecha de contratación y jornada."),
        ("dim_metodo_pago", "Método usado en la transacción."),
    ],
    r">{\raggedright\arraybackslash}p{3.3cm}>{\raggedright\arraybackslash}X",
    "Descripción de las dimensiones",
)
p("El esquema físico se encuentra en sql/ y mantiene las relaciones PK/FK mostradas en el diagrama.")

cap(1, "Construcción del Data Warehouse.")
tabla(
    ["Orden", "Script", "Propósito"],
    [
        ("Base", "01_DW_Elite_Retail_Destino_original.sql", "Crea dimensiones, hecho de ventas, relaciones e índices."),
        ("Mejoras", "02_mejoras_propuestas.sql", "Agrega bitácora, rechazos, hechos complementarios y vistas."),
        ("Acceso", "03_usuario_app.sql", "Define usuarios y permisos mínimos."),
        ("Decisiones", "04_decisiones.sql", "Crea el registro y seguimiento de decisiones."),
    ],
    r">{\raggedright\arraybackslash}p{2cm}>{\raggedright\arraybackslash}p{5.2cm}>{\raggedright\arraybackslash}X",
    "Orden de ejecución de scripts SQL",
)
p(
    "La carga respeta el orden dimensiones → hechos. Las claves sustitutas aíslan el Data Warehouse de cambios en las claves operativas; las claves foráneas protegen la integridad; y los índices de las claves y fechas apoyan uniones y filtros."
)
tabla(
    ["Tabla", "Filas", "Tabla", "Filas"],
    [(a["tabla"], entero(a["filas"]), b["tabla"], entero(b["filas"])) for a, b in zip(R["dw_filas"][::2], R["dw_filas"][1::2])]
    + ([(R["dw_filas"][-1]["tabla"], entero(R["dw_filas"][-1]["filas"]), "", "")] if len(R["dw_filas"]) % 2 else []),
    r">{\raggedright\arraybackslash}Xr>{\raggedright\arraybackslash}Xr",
    "Filas observadas por tabla",
)
items([
    "Validación de conteos entre fuente, hechos y dimensiones.",
    "Validación de claves foráneas sin correspondencia.",
    "Comprobación de duplicados mediante claves de origen.",
    "Conciliación de ventas, margen y cantidad con los KPIs publicados.",
    "Revisión separada de rechazos y advertencias por motivo.",
])

# 6 Fase 3
cap(0, "FASE 3. Análisis estadístico y modelización")
p("Materias que aportan: Métodos y Programas Estadísticos para Ciencia de Datos IV (puntos 6.1 a 6.4) y Modelización Empresarial I (puntos 6.5 a 6.7).")
cap(1, "Análisis exploratorio de datos.")
fig("01_ventas_mensuales.png", "Ventas mensuales")
fig("02_tiendas_m2.png", "Ventas por metro cuadrado de cada tienda", 0.82)
fig("03_categorias.png", "Margen bruto porcentual por categoría con costos observados", 0.82)
p(
    f"Las ventas mensuales tienen un coeficiente de variación de {porcentaje(R['variacion_mensual_cv_pct'])}. La mejor tienda registra {dinero(T['mejor']['ventas'])} y la diferencia entre la mejor y la peor es {porcentaje(T['dif_mejor_peor_pct'])}. "
    f"Sin embargo, la productividad por superficie varía desde {dinero(T['ventas_m2_min']['ventas_m2'])} hasta {dinero(T['ventas_m2_max']['ventas_m2'])} por m²."
)
p(
    f"El {porcentaje(R['pareto_productos']['pct_productos_80_ventas'])} de los productos acumula el ochenta por ciento de las ventas, por lo que no aparece un Pareto concentrado. Además, {entero(R['inactivos']['productos'])} productos inactivos generan {dinero(R['inactivos']['ventas'])}."
)

cap(1, "Identificación de relaciones y patrones.")
vars_corr = ["cantidad", "precio", "costo", "venta", "margen"]
tabla(
    ["Variable"] + [x.capitalize() for x in vars_corr],
    [(fila.capitalize(),) + tuple(decimal(R["correlacion"][fila][col], 2) for col in vars_corr) for fila in vars_corr],
    r">{\raggedright\arraybackslash}p{2.5cm}rrrrr",
    "Matriz de correlación",
)
p(
    rf"La relación más alta es venta-margen, con \(r={decimal(R['correlacion']['venta']['margen'], 2)}\). Cantidad y venta alcanzan \(r={decimal(R['correlacion']['cantidad']['venta'], 2)}\). "
    f"Estas asociaciones son coherentes con la construcción aritmética de las medidas y no prueban causalidad."
)
tabla(
    ["Factor", "Grupos", r"\(F\)", r"\(p\)", r"\(\eta^2\)"],
    [(x["factor"], entero(x["grupos"]), decimal(x["F"], 2), decimal(x["p"], 4), porcentaje(x["eta2_pct"], 3)) for x in R["anova"]["tabla"]],
    r">{\raggedright\arraybackslash}Xrrrr",
    "ANOVA de importe de venta por factor",
)
p(
    f"El ANOVA usa {entero(R['anova']['n'])} observaciones. Categoría presenta \\(F={decimal(R['anova']['tabla'][2]['F'], 2)}\\), \\(p={decimal(R['anova']['tabla'][2]['p'], 4)}\\) y \\(\\eta^2={decimal(R['anova']['tabla'][2]['eta2_pct'], 3)}\\) por ciento. "
    "Aunque el contraste detecta diferencias, el tamaño del efecto es muy pequeño; no justifica una política general sin analizar rentabilidad y capacidad."
)

cap(1, "Aplicación de métodos estadísticos.")
reg_titulos = {
    "tiendas": "Regresión de ventas mensuales por tienda",
    "precio": "Regresión de unidades por precio",
    "diaria": "Regresión de ventas diarias por día de la semana",
}
reg_ec = {
    "tiendas": r"Y_{tm}=\beta_0+\beta_1\,\text{tipo}_t+\beta_2\,\text{región}_t+\beta_3\,\text{miles de m}^2_t+\varepsilon_{tm}",
    "precio": r"\log(Q_i)=\beta_0+\beta_1\log(P_i)+\varepsilon_i",
    "diaria": r"Y_d=\beta_0+\sum_j\beta_j D_{jd}+\varepsilon_d",
}
reg_h = {
    "tiendas": (r"\(H_0\): los coeficientes explicativos son iguales a cero.", r"\(H_1\): al menos un coeficiente es distinto de cero."),
    "precio": (r"\(H_0\): la elasticidad precio es igual a cero.", r"\(H_1\): la elasticidad precio es distinta de cero."),
    "diaria": (r"\(H_0\): las medias condicionadas por día son iguales.", r"\(H_1\): al menos un día presenta una diferencia."),
}
for clave in ("tiendas", "precio", "diaria"):
    d = REG[clave]
    cap(2, reg_titulos[clave])
    p(reg_h[clave][0] + " " + reg_h[clave][1])
    ec(reg_ec[clave])
    tabla(
        ["Variable", r"\(b\)", "EE", r"\(t\)", r"\(p\)"],
        [(nombre_variable(x["var"]), decimal(x["b"], 3), decimal(x["se"], 3), decimal(x["t"], 2), decimal(x["p"], 4)) for x in d["coef"]],
        r">{\raggedright\arraybackslash}p{4.8cm}>{\raggedleft\arraybackslash}p{2.4cm}>{\raggedleft\arraybackslash}p{2.4cm}>{\raggedleft\arraybackslash}p{1.4cm}>{\raggedleft\arraybackslash}p{1.5cm}",
        f"Coeficientes: {reg_titulos[clave].lower()}",
        tamano=r"\scriptsize",
    )
    tabla(
        [r"\(n\)", r"\(F\)", r"\(p_F\)", r"\(R^2\)", "Durbin-Watson", r"\(p_{JB}\)"],
        [(entero(d["n"]), decimal(d["F"], 2), decimal(d["p"], 4), decimal(d["r2"], 3), decimal(d["dw"], 2), decimal(d["jb_p"], 4))],
        r"rrrrrr",
        "Resumen y diagnósticos del modelo",
    )

cap(1, "Interpretación de resultados.")
p(
    rf"El primer resultado es que el tamaño de la tienda no explica sus ventas. Aunque el modelo de tiendas alcanza \(R^2={decimal(REG['tiendas']['r2'], 3)}\), esa capacidad explicativa viene de la región y el formato; el coeficiente de la superficie es negativo y no significativo (\(p={decimal(R['regresion_tiendas']['p_m2'], 4)}\)). Para la empresa esto significa que ampliar un local no garantiza vender más: las decisiones de espacio deben basarse en la venta por metro cuadrado y en el margen, no en los metros por sí solos."
)
p(
    rf"El segundo resultado es que, con estos datos, el precio no explica las unidades vendidas. La elasticidad estimada es prácticamente cero (\(p={decimal(R['regresion_precio']['p'], 4)}\), \(R^2={decimal(REG['precio']['r2'], 3)}\)). Esto no prueba que los clientes sean indiferentes al precio, porque los datos no provienen de un experimento con cambios controlados; lo que indica es que no hay evidencia suficiente para fijar una política general de precios. La forma correcta de averiguarlo es probar cambios de precio en pilotos por producto y tienda."
)
p(
    rf"El tercer resultado es que la semana no muestra un patrón firme. El modelo de ventas diarias no es significativo en conjunto (\(p={decimal(REG['diaria']['p'], 4)}\)) y explica apenas el {porcentaje(100 * REG['diaria']['r2'])} de la variación, de modo que no se justifica rediseñar turnos ni promociones por día."
)
p(
    rf"El ANOVA lleva a la misma lectura. El nivel de fidelidad, el método de pago, el tipo de tienda y la región no cambian el importe promedio de una compra. Llama la atención el caso de la fidelidad: un cliente Gold o Platinum gasta lo mismo por compra que uno Bronze, lo que sugiere que el programa no está premiando el comportamiento que debería. La categoría sí presenta una diferencia estadísticamente significativa, pero explica apenas el {decimal([x for x in R['anova']['tabla'] if x['factor']=='categoria'][0]['eta2_pct'], 3)} % de la variación; con 200.000 observaciones, hasta diferencias mínimas resultan significativas, y esta no alcanza para cambiar el surtido."
)
p(
    "Finalmente, el análisis de sensibilidad muestra que el margen depende sobre todo del precio: una variación de 10 % en el precio mueve el margen en 13,4 %, mientras que la misma variación en el costo lo mueve solo 3,4 %. Por lo tanto, proteger el precio es más importante que recortar costos."
)
p(
    "En conjunto, el negocio resulta muy uniforme: casi ninguna variable distingue a tiendas, días o clientes. Esto puede deberse a que el conjunto de datos es sintético o a que la empresa no diferencia metas ni acciones. En ambos casos la conclusión práctica es la misma: antes de aplicar reglas generales conviene probar con pilotos y medir los resultados."
)

cap(1, "Definición de variables empresariales.")
tabla(
    ["Variable", "Tipo", "Unidad", "Rango de análisis", "Valor base"],
    [
        ("Ventas base V", "No controlable directamente", "£", "Valor observado", dinero(K["ventas"])),
        ("Costo base C", "No controlable directamente", "£", "Valor observado", dinero(COSTO_BASE)),
        ("Cambio de cantidad Δq", "No controlable directamente", "%", "-10 % a +10 %", "0,0 %"),
        ("Cambio de precio Δp", "Controlable", "%", "-10 % a +10 %", "0,0 %"),
        ("Cambio de costo Δc", "Parcialmente controlable", "%", "-10 % a +10 %", "0,0 %"),
    ],
    r">{\raggedright\arraybackslash}p{3.2cm}>{\raggedright\arraybackslash}p{3.4cm}>{\raggedright\arraybackslash}p{1.3cm}>{\raggedright\arraybackslash}p{2.6cm}>{\raggedleft\arraybackslash}X",
    "Variables del modelo empresarial",
)

cap(1, "Construcción del modelo.")
ec(r"M=V(1+\Delta q)(1+\Delta p)-C(1+\Delta q)(1+\Delta c)")
p(
    rf"Los valores base son \(V={entero(K['ventas'])}\) y \(C={entero(COSTO_BASE)}\). En el escenario base, \(\Delta q=\Delta p=\Delta c=0\), por lo que el margen coincide con {dinero(K['margen'])}."
)
items([
    "La cantidad modifica ventas y costo en la misma proporción.",
    "El precio modifica el ingreso, pero no el costo unitario.",
    "El costo unitario modifica el costo total, pero no el ingreso.",
    "No se modelan interacciones adicionales, impuestos, capacidad ni reacción competitiva.",
    "Los escenarios son pruebas de sensibilidad, no pronósticos causales.",
])

cap(1, "Análisis de escenarios.")
tabla(
    ["Escenario", r"\(\Delta q\)", r"\(\Delta p\)", r"\(\Delta c\)", "Ventas", "Margen", "Variación"],
    [(x["escenario"], porcentaje(100*x["dq"]), porcentaje(100*x["dp"]), porcentaje(100*x["dc"]), dinero(x["ventas"]), dinero(x["margen"]), porcentaje(x["var_pct"])) for x in R["escenarios"]],
    r">{\raggedright\arraybackslash}Xrrrrrr",
    "Escenarios empresariales",
)
tabla(
    ["Variable", "Efecto con -10 %", "Efecto con +10 %"],
    [(x["variable"], porcentaje(x["menos10"]), porcentaje(x["mas10"])) for x in R["sensibilidad"]],
    r">{\raggedright\arraybackslash}Xrr",
    "Sensibilidad del margen",
)
p(
    f"El escenario pesimista reduce el margen en {porcentaje(abs(R['escenarios'][0]['var_pct']))}, mientras el optimista lo eleva en {porcentaje(R['escenarios'][2]['var_pct'])}. "
    f"La mayor sensibilidad corresponde al precio, con efectos de {porcentaje(R['sensibilidad'][1]['menos10'])} y {porcentaje(R['sensibilidad'][1]['mas10'])}. Esto exige probar precio y volumen conjuntamente."
)

# 7 Fase 4
cap(0, "FASE 4. Análisis financiero y de marketing")
p("Materias que aportan: Dirección Financiera (puntos 7.1 a 7.3) y Dirección de Marketing (puntos 7.4 a 7.7).")
cap(1, "Análisis de indicadores financieros.")
tabla(
    ["Indicador", "Valor"],
    [
        ("Ventas", dinero(K["ventas"])),
        ("Margen bruto", dinero(K["margen"])),
        ("Margen bruto porcentual", porcentaje(FM["margen_bruto_pct"])),
        ("Ventas por empleado", dinero(FM["ventas_por_empleado"])),
        ("Ventas por m²", dinero(FM["ventas_por_m2"])),
        ("Gasto anual por cliente", dinero(FM["gasto_anual_cliente"])),
        ("CLV", dinero(FM["clv"])),
    ],
    r">{\raggedright\arraybackslash}Xr",
    "Indicadores financieros",
)

cap(1, "Evaluación de alternativas de decisión.")
ec(r"VAN=-I_0+\sum_{t=1}^{3}\frac{FC_t}{(1+0{,}12)^t}")
p(
    f"Las alternativas se evaluaron a {entero(AL['anios'])} años con una tasa de {porcentaje(AL['tasa_pct'])}. El puntaje combina VAN normalizado, riesgo bajo y facilidad:"
)
ec(r"Puntaje=0{,}50\,VAN_{norm}+0{,}25\,Riesgo+0{,}25\,Facilidad")
tabla(
    ["Alternativa", "Inversión", "VAN", "TIR", "Payback", "Puntaje"],
    [(
        x["alternativa"], dinero(x["inversion"]), dinero(x["van"]),
        porcentaje(x["tir_pct"]) if x["tir_pct"] is not None else "No aplica",
        f"{decimal(x['payback_anios'], 1)} años" if x["payback_anios"] is not None else "No recupera",
        decimal(x["puntaje"], 2),
    ) for x in AL["tabla"]],
    r">{\raggedright\arraybackslash}Xrrrrr",
    "Evaluación financiera y multicriterio",
)
tabla(
    ["Alternativa", "Qué es", "Supuesto financiero declarado"],
    [(x["alternativa"], {
        "Reactivar clientes en riesgo": "Campaña CRM para clientes valiosos que dejaron de comprar.",
        "Validar en caja empleado + tienda + producto activo": "Control en el TPS que impide registrar ventas incoherentes.",
        "Rediseñar programa de fidelidad": "Nuevos beneficios ligados al gasto real del cliente.",
        "Consolidar proveedores (100 → 40)": "Concentrar compras para negociar mejores precios.",
        "Cerrar la tienda con menor venta por m²": "Cerrar el local menos productivo por superficie.",
    }[x["alternativa"]], x["supuesto"]) for x in AL["tabla"]],
    r">{\raggedright\arraybackslash}p{3.6cm}>{\raggedright\arraybackslash}p{4.2cm}>{\raggedright\arraybackslash}X",
    "Descripción y supuestos de las alternativas",
    tamano=r"\scriptsize",
)
fig("09_van.png", "VAN y TIR de las alternativas con VAN positivo", 0.9)

cap(1, "Impacto financiero de las decisiones.")
p(
    f"La alternativa con mayor VAN es «{max(AL['tabla'], key=lambda x: x['van'])['alternativa']}», con {dinero(max(AL['tabla'], key=lambda x: x['van'])['van'])}. Sin embargo, el mayor puntaje lo obtiene «{AL['tabla'][0]['alternativa']}» ({decimal(AL['tabla'][0]['puntaje'])}): aunque su VAN es menor, tiene la TIR más alta ({porcentaje(AL['tabla'][0]['tir_pct'])}), recupera la inversión en {decimal(AL['tabla'][0]['payback_anios'], 1)} años y es la más sencilla y menos riesgosa de ejecutar. "
    "El programa de fidelidad apenas cubre su inversión, con una TIR cercana a la tasa de descuento del 12 %."
)
p(
    f"Cerrar la tienda con menor venta por metro cuadrado destruye valor: su VAN es de {dinero(AL['tabla'][-1]['van'])}. Esa tienda es poco productiva por superficie, pero el margen total que genera es demasiado grande para perderlo; el ahorro en alquiler y personal no lo compensa."
)
p(
    "Estos resultados dependen de supuestos. El beneficio puede tardar más de lo previsto, la respuesta de los clientes puede ser menor y los costos pueden aumentar. Además, los VAN no deben sumarse sin cuidado cuando dos iniciativas persiguen la misma mejora de ventas. Por eso cada iniciativa debe empezar como piloto, con un valor inicial, una meta y una regla clara para detenerla si no avanza."
)

cap(1, "Análisis de clientes y mercado.")
p(
    r"El conjunto de datos no trae competidores, así que no se puede calcular la cuota de mercado de Elite Retail. Lo que sí se puede medir es cómo se reparten sus propias ventas, con el índice de Herfindahl-Hirschman (HHI), donde \(s_i\) es el porcentaje de ventas de cada grupo:"
)
ec(r"HHI=\sum_{i=1}^{n}s_i^2\qquad(\text{de }0\text{ a }10\,000)")
fig("08_mercado.png", "Participación interna de las ventas por región, tipo de tienda y categoría", 1.0)
tabla(
    ["Dimensión", "HHI", "Lectura", "Implicación"],
    [
        ("Tipo de tienda", entero(R["mercado"]["tipo"]["hhi"]), "Concentrado: 3 formatos", "Los supermercados llevan el 40 % de la venta; una falla en ese formato pesa mucho."),
        ("Región", entero(R["mercado"]["region"]["hhi"]), "Moderado", "Central, North y West suman 80 %; South y East son mercados por desarrollar."),
        ("Categoría", entero(R["mercado"]["categoria"]["hhi"]), "Disperso: 10 categorías casi iguales", "No hay una categoría estrella; el surtido es equilibrado."),
        ("Proveedor", entero(R["mercado"]["proveedores_hhi"]), "Muy disperso: 100 proveedores", "Poco poder de negociación: base para consolidar compras."),
    ],
    r">{\raggedright\arraybackslash}p{2.4cm}r>{\raggedright\arraybackslash}p{3.6cm}>{\raggedright\arraybackslash}X",
    "Concentración interna de las ventas",
    tamano=r"\scriptsize",
)

cap(1, "Segmentación.")
fig("06_rfm.png", "Segmentos RFM de clientes", 0.8)
tabla(
    ["Segmento", "Clientes", "Ventas", "Recencia", "% ventas"],
    [(x["segmento"], entero(x["clientes"]), dinero(x["ventas"]), f"{decimal(x['recencia_media'], 1)} días", porcentaje(x["pct_ventas"])) for x in R["segmentos"]],
    r">{\raggedright\arraybackslash}p{4.2cm}r>{\raggedleft\arraybackslash}p{3.2cm}rr",
    "Segmentación RFM",
)
p(
    f"Los Campeones concentran {porcentaje(R['segmentos'][0]['pct_ventas'])} de las ventas. El grupo En riesgo reúne {entero(R['segmentos'][1]['clientes'])} clientes y {dinero(R['segmentos'][1]['ventas'])}; es una prioridad porque combina valor histórico con recencia deteriorada."
)

cap(1, "Indicadores de marketing.")
tabla(
    ["Indicador", "Valor", "Uso"],
    [
        ("Frecuencia media", decimal(FM["frecuencia_media"], 1), "Dimensionar contacto y repetición."),
        ("Gasto anual por cliente", dinero(FM["gasto_anual_cliente"]), "Comparar valor de segmentos."),
        ("Retención", porcentaje(FM["retencion_pct"]), "Vigilar continuidad de la relación."),
        ("CLV", dinero(FM["clv"]), "Limitar inversión de captación y retención."),
        ("Ventas del 20 % de clientes que más compran", porcentaje(R["pct_ventas_top20_clientes"]), "Medir concentración de ingresos."),
    ],
    r">{\raggedright\arraybackslash}p{3.2cm}>{\raggedleft\arraybackslash}p{3cm}>{\raggedright\arraybackslash}X",
    "Indicadores de marketing",
)
p(f"El CLV sigue el supuesto declarado en los resultados: {FM['clv_supuesto']}.")

cap(1, "Identificación de oportunidades comerciales.")
items([
    f"Reactivar el segmento En riesgo, que representa {porcentaje(R['segmentos'][1]['pct_ventas'])} de las ventas.",
    f"Revisar el programa de fidelidad porque {R['nivel_vs_gasto'][0].lower() + R['nivel_vs_gasto'][1:]}.",
    f"Depurar productos inactivos que todavía generan {dinero(R['inactivos']['ventas'])}.",
    f"Negociar compras con evidencia: los tres principales proveedores explican {porcentaje(R['proveedores']['top3_pct'])}.",
    "Usar CLV y margen, no solo ventas, para fijar el máximo de una campaña por segmento.",
])

# 8 Fase 5
cap(0, "FASE 5. Optimización y toma de decisiones")
p("Materia que aporta: Optimización Empresarial I. Esta fase formaliza la elección entre alternativas mediante modelos de optimización.")
CA = R["cartera"]
cap(1, "Definición del problema de decisión.")
p(
    "La Fase 4 evaluó cada alternativa por separado. Pero la empresa no elige una sola: dispone de un techo de inversión y debe decidir qué combinación de iniciativas financiar. Ese es el problema de decisión de esta fase, y se resuelve con optimización. "
    f"Se asume un techo de inversión de {dinero(CA['techo'])} para el primer año, equivalente a menos del 0,2 % de las ventas anuales. Solo entran al modelo las alternativas con VAN positivo; cerrar la tienda queda descartado desde la Fase 4."
)
p(
    "Una vez elegida la cartera, aparece una segunda decisión de nivel táctico: cómo repartir el presupuesto promocional entre categorías. Se resuelve con un segundo modelo, de programación lineal."
)
cap(1, "Variables y restricciones.")
cap(2, "Modelo 1: cartera de iniciativas")
p(r"Sea \(y_j\in\{0,1\}\) la decisión de financiar la alternativa \(j\) (1 = se financia), \(VAN_j\) su valor actual neto e \(I_j\) su inversión inicial.")
ec(r"\max Z_1=\sum_j VAN_j\,y_j")
ec(r"\sum_j I_j\,y_j\leq " + entero(CA["techo"]).replace(".", r"\,") + r"\qquad y_j\in\{0,1\}")
p("Es un problema de programación entera binaria (tipo mochila): cada iniciativa se hace completa o no se hace, y la suma de inversiones no puede superar el techo.")
cap(2, "Modelo 2: reparto del presupuesto promocional")
p(
    f"El presupuesto promocional es {dinero(O['presupuesto'])}. El supuesto registrado es: {O['supuesto']}. "
    r"Sea \(x_i\) el monto asignado a la categoría \(i\) y \(m_i\) su margen porcentual."
)
ec(r"\max Z_2=\sum_i (2m_i-1)x_i")
ec(r"\sum_i x_i=" + entero(O["presupuesto"]).replace(".", r"\,") + r"\qquad 25\,000\leq x_i\leq100\,000\quad \forall i")
p(
    r"El coeficiente \((2m_i-1)\) sale del supuesto: cada libra de promoción genera dos libras de venta, que aportan \(2m_i\) de margen, menos la libra invertida. Las cotas evitan dejar una categoría sin promoción o concentrar todo en una sola. El modelo es lineal: no considera saturación ni interacción entre categorías, por lo que debe recalcularse con datos reales de cada campaña."
)

cap(1, "Aplicación del modelo de optimización.")
cap(2, "Resultado del modelo 1")
tabla(
    ["Alternativa", "Inversión", "VAN", "Decisión"],
    [(x["alternativa"], dinero(x["inversion"]), dinero(x["van"]), "Se financia" if x["elegida"] else "No entra") for x in CA["tabla"]],
    r">{\raggedright\arraybackslash}Xrrl",
    "Cartera óptima de iniciativas con techo de inversión",
)
p(
    f"La cartera óptima financia {', '.join('«' + x['alternativa'] + '»' for x in CA['tabla'] if x['elegida'])}: invierte {dinero(CA['inversion_total'])} y suma un VAN de {dinero(CA['van_total'])}. "
    f"La mejor alternativa aislada, «{CA['mejor_sola']['alternativa']}», solo aporta {dinero(CA['mejor_sola']['van'])}; combinarla con la reactivación aprovecha casi todo el techo. "
    "Consolidar proveedores no entra: por sí sola consume todo el techo y aporta menos VAN que la combinación elegida. El programa de fidelidad tiene un VAN casi nulo para su inversión."
)
cap(2, "Resultado del modelo 2")
tabla(
    ["Categoría", "Margen", "Presupuesto óptimo"],
    [(x["categoria"], porcentaje(x["margen_pct"]), dinero(x["presupuesto"])) for x in O["reparto"]],
    r">{\raggedright\arraybackslash}Xrr",
    "Asignación óptima del presupuesto promocional",
)
p(
    f"El modelo produce un margen neto de {dinero(O['margen_neto_optimo'])}, frente a {dinero(O['margen_neto_uniforme'])} con reparto uniforme ({dinero(O['presupuesto'] / len(O['reparto']))} por categoría): una mejora de {dinero(O['margen_neto_optimo'] - O['margen_neto_uniforme'])}. "
    f"Lleva al máximo a {', '.join(x['categoria'] for x in O['reparto'] if x['presupuesto'] == max(y['presupuesto'] for y in O['reparto']))}, que tienen mayor margen, y deja en el mínimo a las demás. La mejora es pequeña porque los márgenes por categoría son muy parecidos (73 % a 77 %); lo valioso es que la regla de asignación queda explícita y se puede recalcular."
)

cap(1, "Selección de la mejor alternativa.")
p(
    f"Con la evidencia de las Fases 4 y 5, la decisión recomendada es ejecutar la cartera formada por «{AL['tabla'][0]['alternativa']}» y «{AL['tabla'][1]['alternativa']}». "
    f"La primera obtiene el mayor puntaje multicriterio ({decimal(AL['tabla'][0]['puntaje'])}): bajo riesgo, ejecución sencilla y recuperación en {decimal(AL['tabla'][0]['payback_anios'], 1)} años, por lo que conviene iniciarla primero como piloto. "
    f"La segunda aporta el mayor VAN y además corrige la causa principal de las alertas de calidad (ventas registradas por empleados de otra tienda), lo que mejora la confiabilidad de todos los indicadores."
)
p(
    "El presupuesto promocional de la reactivación se reparte según el modelo 2. Cada iniciativa se registra en el sistema con responsable, indicador, valor inicial, meta y plazo; si a mitad del plazo el indicador no avanza, la regla es revisar el supuesto antes de seguir invirtiendo."
)
fig("07_alternativas.png", "Puntaje multicriterio de las alternativas de decisión", 0.82)

# 9 Fase 6: solo cuatro puntos
cap(0, "FASE 6. Integración y solución de Business Intelligence")
p("Aportan todas las materias: esta fase integra los datos, los análisis y los modelos de las fases anteriores en una solución de inteligencia de negocios.")
cap(1, "Integración de datos, análisis y modelos.")
p(
    "La solución sigue la arquitectura clásica de inteligencia de negocios: los datos suben desde las fuentes operativas, se integran y depuran en el ETL, se organizan en el Data Warehouse, se transforman en evidencia en la capa de análisis y modelos, y llegan a cada usuario por los tableros, la aplicación móvil o UMA. La gobernanza no es una capa más: atraviesa todas, porque cada paso debe poder auditarse."
)
w(FT.arquitectura_capas("Arquitectura de la solución de inteligencia de negocios por capas"))
tabla(
    ["Capa", "Qué recibe", "Qué hace", "Qué entrega"],
    [
        ("Fuentes", "La operación diaria", "Registra ventas, clientes, productos, proveedores, tiendas y personal.", "Tablas transaccionales"),
        ("Integración (ETL)", "Filas nuevas de las fuentes", "Valida reglas, separa rechazos, marca advertencias y carga en orden.", "Datos limpios y bitácora de carga"),
        ("Data Warehouse", "Datos integrados", "Los organiza en un modelo estrella con un grano único.", "Una sola versión de los datos"),
        ("Análisis y modelos", "Consultas al DW", "Calcula KPIs, pruebas estadísticas, escenarios, VAN/TIR, RFM y la optimización.", "Resultados reproducibles"),
        ("Presentación", "Resultados de los modelos", "Muestra a cada rol solo lo que necesita para decidir.", "Tableros, app iPhone y respuestas de UMA"),
        ("Usuarios", "Evidencia y alternativas", "Eligen, asignan responsable y meta, y registran avances.", "Decisiones medibles"),
    ],
    r">{\raggedright\arraybackslash}p{2.4cm}>{\raggedright\arraybackslash}p{2.6cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{3.0cm}",
    "Función de cada capa de la arquitectura",
    tamano=r"\scriptsize",
)
cap(2, "Integración de los datos")
p(
    "La integración se ejecuta como un proceso por lotes incremental: en cada corrida solo se leen las ventas posteriores a la última carga. Primero se actualizan las dimensiones, porque los hechos necesitan sus claves; luego se validan las ventas y se cargan. Una venta imposible (sin cliente o sin producto) se rechaza; una venta sospechosa (por ejemplo, registrada por un empleado de otra tienda) se carga igual, pero queda marcada como advertencia para no alterar los totales y que el problema quede a la vista."
)
w(FT.flujo_etl("Flujo del proceso de integración (ETL) con su ruta de rechazos"))
cap(2, "Integración del análisis y los modelos")
p(
    "Todos los análisis del informe (Fases 3, 4 y 5) se calculan en un solo proceso que lee el Data Warehouse y publica sus resultados en un archivo común. El informe, los tableros web, la aplicación iPhone y UMA leen ese mismo archivo. Así, un KPI o el VAN de una alternativa tiene el mismo valor en todos los canales y no existen cifras copiadas a mano."
)
cap(2, "Seguridad y acceso por rol")
tabla(
    ["Rol", "Qué ve", "Qué puede hacer"],
    [
        ("Gerente general", "Resumen, clientes, alternativas, análisis y calidad", "Aprobar decisiones, fijar metas y registrar mediciones"),
        ("Compras", "Proveedores, categorías, precios y presupuesto promocional", "Proponer y seguir acciones de su área"),
        ("Administrador", "Estado de cargas, bitácora y rechazos", "Ejecutar el ETL y revisar fallas"),
    ],
    r">{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X",
    "Acceso de cada rol a la solución",
)
p(
    "Se aplica el principio de mínimo privilegio también en la base de datos: la aplicación usa un usuario que solo lee el Data Warehouse y no ve datos personales de clientes, y el ETL usa otro usuario distinto. Las decisiones nunca se borran: cada cambio de estado y cada medición quedan registrados con usuario y fecha."
)
cap(2, "Ciclo de seguimiento de las decisiones")
w(FT.ciclo_decision("Ciclo de seguimiento de una decisión dentro del DSS"))
p(
    "El ciclo aplica las fases de Simon a la operación diaria. Un KPI o una alerta detecta la brecha; el análisis explica el patrón; la evaluación compara alternativas; el gerente elige una y le asigna responsable, indicador, valor inicial, meta y plazo; durante la ejecución se registran mediciones; y al cierre se compara el resultado con la meta. El avance se mide así:"
)
ec(r"\text{avance}=\frac{\text{valor actual}-\text{valor inicial}}{\text{meta}-\text{valor inicial}}\times 100")
p(
    "El avance mide progreso hacia la meta, no causalidad: para atribuir el cambio a la decisión hace falta un piloto con grupo de comparación. Lo importante es que el resultado vuelve al sistema como nueva evidencia y cierra el ciclo."
)

cap(1, "Visualización de KPIs.")
p("Cada rol ve solo las pantallas que necesita. La tabla indica qué KPI muestra cada pantalla y qué decisión apoya; a continuación se muestran las pantallas reales de la aplicación.")
tabla(
    ["Pantalla", "KPIs o evidencia principal", "Decisión que apoya"],
    [
        ("Resumen", "Ventas, crecimiento, margen, clientes, ticket y ventas frente a meta.", "Detectar desvíos y priorizar la revisión gerencial."),
        ("Clientes", "Retención, CLV, gasto anual, frecuencia, concentración y segmentos RFM.", "Elegir qué grupos retener, desarrollar o reactivar."),
        ("Decisiones", "Opciones, puntaje, inversión, estado, responsable, meta y avance.", "Aprobar una alternativa, medirla y cerrarla con evidencia."),
        ("Análisis", "Superficie, precio, día, Pareto y ventas por m².", "Evitar reglas generales no respaldadas y definir pilotos."),
        ("Calidad", "Ventas con alerta, motivos, acciones y filas afectadas.", "Corregir causas sin perder trazabilidad ni alterar totales."),
        ("Compras", "Proveedores, concentración, productos inactivos, categorías y tendencia.", "Negociar, depurar catálogo y preparar promociones."),
        ("Precios y promociones", "Elasticidad, escenario de costos y reparto optimizado.", "Probar precios y asignar el presupuesto por margen."),
        ("Sistema", "Última carga, filas del hecho, pendientes, rechazos y bitácora.", "Reejecutar, investigar una falla o escalar continuidad."),
        ("iPhone", "Versión móvil de resumen, decisiones, análisis y calidad.", "Consultar y actualizar seguimiento fuera del escritorio."),
    ],
    r">{\raggedright\arraybackslash}p{2.8cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X",
    "KPIs y decisiones asociadas a cada pantalla",
    tamano=r"\scriptsize",
)
fig("web_resumen.jpg", "Resumen ejecutivo de KPIs en la aplicación web", 0.88)
fig("web_clientes.jpg", "Clientes y segmentos en la aplicación web", 0.88)
fig("web_decisiones.jpg", "Registro y seguimiento de decisiones", 0.88)
fig("web_analisis.jpg", "Interpretación de modelos para la gerencia", 0.88)
fig("web_calidad.jpg", "Alertas y tratamiento de calidad de datos", 0.88)
fig("web_compras.jpg", "Proveedores y categorías para el rol de compras", 0.88)
fig("web_admin.jpg", "Bitácora y estado técnico para el administrador", 0.88)
w(r"\begin{figure}[H]\centering\includegraphics[width=0.24\linewidth]{ios_resumen.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_decisiones.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_analisis.jpg}\hfill\includegraphics[width=0.24\linewidth]{ios_calidad.jpg}\caption{Aplicación iPhone: Resumen, Decisiones, Análisis y Calidad}\end{figure}")
cap(1, "Presentación de resultados.")
tabla(
    ["Fase", "Evidencia", "Implicación para la decisión"],
    [
        ("Identificación", f"{porcentaje(Q['ventas_con_algun_problema_pct'])} de ventas con alguna alerta.", "La calidad debe tratarse como parte de la decisión, no como limpieza aislada."),
        ("Datos", f"{entero(filas_dw('fact_ventas'))} filas en fact_ventas.", "Existe una base integrada y trazable para comparar indicadores."),
        ("Estadística", rf"Superficie con \(p={decimal(R['regresion_tiendas']['p_m2'], 4)}\) y precio con \(p={decimal(R['regresion_precio']['p'], 4)}\).", "No se justifican reglas generales de expansión o precio."),
        ("Finanzas", f"Primera alternativa: {AL['tabla'][0]['alternativa']}.", "Conviene comenzar con una acción de retorno positivo y ejecución manejable."),
        ("Marketing", f"En riesgo: {entero(R['segmentos'][1]['clientes'])} clientes y {porcentaje(R['segmentos'][1]['pct_ventas'])} de ventas.", "La reactivación tiene un segmento objetivo identificable."),
        ("Optimización", f"Cartera de {dinero(R['cartera']['inversion_total'])} con VAN de {dinero(R['cartera']['van_total'])}; promoción {dinero(O['margen_neto_optimo'])} frente a {dinero(O['margen_neto_uniforme'])}.", "Conviene financiar dos iniciativas complementarias y repartir la promoción por margen."),
        ("BI", "Web, iPhone, UMA, bitácora y registro de decisiones.", "La recomendación puede ejecutarse, medirse y auditarse."),
    ],
    r">{\raggedright\arraybackslash}p{2.5cm}>{\raggedright\arraybackslash}p{5cm}>{\raggedright\arraybackslash}X",
    "Síntesis de resultados y significado empresarial",
    tamano=r"\scriptsize",
)
p("Cada fase entrega la evidencia que necesita la siguiente: sin datos confiables no hay análisis válido, y sin seguimiento no se sabe si la decisión funcionó.")

cap(1, "Recomendaciones para la toma de decisiones.")
tabla(
    ["Recomendación", "Responsable", "Indicador", "Plazo de control"],
    [
        (f"Ejecutar un piloto de «{AL['tabla'][0]['alternativa']}».", "Gerente y marketing", "Clientes reactivados, margen y costo por recuperación", f"Dentro del payback modelado: {decimal(AL['tabla'][0]['payback_anios'], 1)} años"),
        (f"Implementar «{AL['tabla'][1]['alternativa']}» en el TPS.", "Administrador y gerente de operaciones", "Ventas con alerta empleado-tienda y avance de metas", f"Dentro del payback modelado: {decimal(AL['tabla'][1]['payback_anios'], 1)} años"),
        ("Corregir productos inactivos y fechas incoherentes en origen.", "Administrador y responsables del TPS", "Ventas con alerta por motivo", "En cada carga"),
        ("Revisar tiendas por productividad y margen antes de ampliar o cerrar.", "Gerente de operaciones", "Ventas y margen por m²", "Antes de toda decisión de espacio"),
        ("Probar precio por producto y tienda con comparación controlada.", "Compras y comercial", "Unidades, margen y elasticidad observada", "Durante cada piloto"),
        ("Aplicar el reparto optimizado y recalcularlo con márgenes actualizados.", "Compras", "Margen neto promocional", "Antes de cada campaña"),
        ("Registrar responsable, meta, valor inicial, mediciones y cierre.", "Gerente", "Avance e historial de decisiones", "En cada revisión de gestión"),
        ("Revisar permisos, bitácora y acceso a datos personales.", "Administrador", "Accesos denegados, fallas y eventos auditados", "En cada revisión de seguridad"),
    ],
    r">{\raggedright\arraybackslash}p{4cm}>{\raggedright\arraybackslash}p{3cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{3cm}",
    "Recomendaciones con responsable, indicador y plazo",
    tamano=r"\scriptsize",
)

# 10 Conclusiones
cap(0, "Conclusiones")
cap(1, "Conclusiones")
p(
    f"El proyecto cumplió su objetivo general: Elite Retail pasa de tener datos dispersos y con errores a una cadena completa que convierte esos datos en evidencia, la evidencia en alternativas evaluadas y la alternativa elegida en una acción con responsable y medición. A continuación se presentan las conclusiones según cada objetivo específico."
)
p(
    f"En cuanto a la integración de los datos, el ETL incremental cargó {entero(filas_dw('fact_ventas'))} líneas de venta y dejó registro de cada carga. El hallazgo más importante fue que el {porcentaje(Q['ventas_con_algun_problema_pct'])} de las ventas presenta al menos una alerta de calidad; separar esas alertas de los rechazos permitió conservar los totales sin ocultar el problema. "
    "El Data Warehouse, diseñado como modelo estrella con una línea de venta como grano, permite que el informe, la web y el iPhone usen las mismas definiciones de cada indicador."
)
p(
    "El análisis estadístico mostró un negocio muy uniforme: ni el tamaño de la tienda, ni el precio, ni el día de la semana, ni el nivel de fidelidad explican las ventas. La principal conclusión práctica es que la empresa no debe aplicar reglas generales de expansión o precios sin probarlas antes, y que su programa de fidelidad no está diferenciando a los clientes."
)
p(
    f"En la evaluación financiera y de marketing, la mejor alternativa individual es «{AL['tabla'][0]['alternativa']}», con una TIR de {porcentaje(AL['tabla'][0]['tir_pct'])} y recuperación en {decimal(AL['tabla'][0]['payback_anios'], 1)} años, dirigida a un segmento concreto de {entero(R['segmentos'][1]['clientes'])} clientes. "
    f"La optimización de cartera, con un techo de {dinero(R['cartera']['techo'])}, recomienda combinarla con la validación en caja, para un VAN conjunto de {dinero(R['cartera']['van_total'])}; y el modelo de promoción mejora el margen frente a un reparto uniforme."
)
p(
    "Por último, la solución de inteligencia de negocios entrega a cada rol solo la información que necesita y registra cada decisión con su meta y sus mediciones. La principal lección del caso es que el valor no está en un modelo aislado, sino en poder repetir el ciclo completo cada vez que cambian los datos."
)
cap(1, "Limitaciones")
items([
    "El conjunto de datos es sintético y presenta una uniformidad que limita la generalización.",
    "No existen datos de competidores; las participaciones y HHI son internos.",
    "Los escenarios y flujos financieros dependen de supuestos declarados, no de experimentos causales.",
    "La regresión de precio presenta residuos no normales y debe interpretarse con cautela.",
    "Los hechos complementarios sin filas no permiten evaluar todavía inventario y devoluciones.",
    "La decisión final requiere pilotos, costos actualizados y seguimiento posterior.",
])

# Bibliografía
w(r"\begin{thebibliography}{9}\addcontentsline{toc}{chapter}{BIBLIOGRAFÍA}")
referencias = [
    ("chapman", "Chapman, P. et al. (2000). CRISP-DM 1.0: Step-by-step data mining guide. SPSS."),
    ("gorry", "Gorry, G. A. y Scott Morton, M. S. (1971). A framework for management information systems. Sloan Management Review."),
    ("inmon", "Inmon, W. H. (2005). Building the Data Warehouse (4.ª ed.). Wiley."),
    ("kimball", "Kimball, R. y Ross, M. (2013). The Data Warehouse Toolkit. Wiley."),
    ("power", "Power, D. J. (2002). Decision Support Systems: Concepts and Resources for Managers. Quorum Books."),
    ("sharda", "Sharda, R., Delen, D. y Turban, E. (2018). Business Intelligence, Analytics, and Data Science. Pearson."),
    ("simon", "Simon, H. A. (1977). The New Science of Management Decision. Prentice Hall."),
    ("sprague", "Sprague, R. H. (1980). A framework for the development of decision support systems. MIS Quarterly."),
    ("dataset", "Taylson, N. (2025). Elite Retail Transaction Dataset - UK. Kaggle. CC BY 4.0."),
]
for clave, referencia in referencias:
    w(rf"\bibitem{{{clave}}} {e(referencia)}")
w(r"\end{thebibliography}", r"\end{document}")

open(f"{OUT}/informe.tex", "w", encoding="utf-8").write("\n".join(L))
resultado = subprocess.run(
    ["tectonic", "-X", "compile", "informe.tex"], cwd=OUT, capture_output=True, text=True
)
print(resultado.stdout[-2000:])
print(resultado.stderr[-5000:])
if resultado.returncode:
    raise SystemExit(resultado.returncode)
pdf = f"{OUT}/informe.pdf"
if not os.path.exists(pdf):
    raise SystemExit("Tectonic no produjo informe.pdf")
shutil.copy(pdf, f"{B}/informe/Informe_Elite_Retail_LaTeX.pdf")
print("PDF listo")
