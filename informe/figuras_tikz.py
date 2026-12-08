"""Figuras TikZ del informe, con la tipografía y los colores del documento."""

ESTILOS = r"""font=\small, >=Stealth,
  caja/.style={draw=tinta!70, line width=0.8pt, fill=gray!6, rounded corners=3pt, align=center, inner sep=4pt},
  clave/.style={draw=acento, line width=1pt, fill=crema!45, rounded corners=3pt, align=center, inner sep=4pt},
  persona/.style={draw=oscuro, line width=0.8pt, fill=oscuro, text=white, rounded corners=6pt, align=center, inner sep=4pt},
  banda/.style={draw=acento!75, line width=0.8pt, fill=crema!30, rounded corners=3pt, align=center, inner sep=4pt},
  fl/.style={->, line width=0.8pt, color=tinta!75}"""


def _fig(cuerpo, capt):
    return rf"""\begin{{figure}}[H]\centering
\begin{{tikzpicture}}[{ESTILOS}]
{cuerpo}
\end{{tikzpicture}}
\caption{{{capt}}}\end{{figure}}"""


def ishikawa(capt):
    """Ishikawa 6M con espina horizontal y conexiones rectas."""
    return _fig(r"""
\draw[line width=1.2pt, color=tinta!80] (-6.1,0) -- (5.0,0);
\draw[line width=1.2pt, color=tinta!80] (5.0,0) -- (4.35,0.38);
\draw[line width=1.2pt, color=tinta!80] (5.0,0) -- (4.35,-0.38);
\node[clave, text width=3.1cm, minimum height=1.05cm, anchor=west] at (5.05,0)
  {\textbf{Decisiones sin información confiable}};

\draw[line width=0.85pt, color=tinta!70] (-4.8,0) -- (-5.8,2.0);
\draw[line width=0.85pt, color=tinta!70] (-1.7,0) -- (-2.7,2.0);
\draw[line width=0.85pt, color=tinta!70] (1.4,0) -- (0.4,2.0);
\draw[line width=0.85pt, color=tinta!70] (-3.3,0) -- (-4.3,-2.0);
\draw[line width=0.85pt, color=tinta!70] (-0.2,0) -- (-1.2,-2.0);
\draw[line width=0.85pt, color=tinta!70] (2.9,0) -- (1.9,-2.0);

\node[caja, text width=2.65cm, anchor=south] at (-5.8,2.0)
  {\textbf{Mano de obra}\\{\scriptsize responsables no definidos}};
\node[caja, text width=2.65cm, anchor=south] at (-2.7,2.0)
  {\textbf{Métodos}\\{\scriptsize ETL no implementado}};
\node[caja, text width=2.65cm, anchor=south] at (0.4,2.0)
  {\textbf{Maquinaria}\\{\scriptsize DW sin carga}};
\node[caja, text width=2.65cm, anchor=north] at (-4.3,-2.0)
  {\textbf{Materiales}\\{\scriptsize datos con alertas}};
\node[caja, text width=2.65cm, anchor=north] at (-1.2,-2.0)
  {\textbf{Medición}\\{\scriptsize indicadores dispersos}};
\node[caja, text width=2.65cm, anchor=north] at (1.9,-2.0)
  {\textbf{Medio ambiente}\\{\scriptsize fuentes desconectadas}};
""", capt)


def estrella(capt):
    """Modelo estrella con claves explícitas y grano de una línea de venta."""
    dimensiones = [
        ("dim\\_tiempo", "PK tiempo\\_key", 90),
        ("dim\\_tienda", "PK tienda\\_key", 38),
        ("dim\\_producto", "PK producto\\_key", -14),
        ("dim\\_proveedor", "PK proveedor\\_key", -66),
        ("dim\\_empleado", "PK empleado\\_key", -114),
        ("dim\\_cliente", "PK cliente\\_key", -166),
        ("dim\\_metodo\\_pago", "PK metodo\\_pago\\_key", 142),
    ]
    cuerpo = [r"""\node[clave, text width=4.0cm, minimum height=2.2cm] (f) at (0,0)
{\textbf{fact\_ventas}\\{\scriptsize PK venta\_key}\\{\scriptsize FK tiempo, tienda, producto, proveedor,}\\{\scriptsize empleado, cliente y método de pago}\\{\scriptsize cantidad, precio, costo y margen}};"""]
    for i, (nombre, pk, angulo) in enumerate(dimensiones):
        cuerpo.append(
            rf"\node[caja, text width=3.0cm, minimum height=1.0cm] (d{i}) "
            rf"at ({angulo}:4.6cm and 3.35cm) {{\textbf{{{nombre}}}\\{{\scriptsize {pk}}}}};"
        )
        cuerpo.append(rf"\draw[line width=0.8pt, color=tinta!65] (f) -- (d{i});")
    return _fig("\n".join(cuerpo), capt)


def arquitectura(capt):
    """Arquitectura BI estándar con gobierno y seguridad transversales."""
    return _fig(r"""
\node[caja, text width=1.75cm, minimum height=1.15cm] (fuentes) at (-6.25,0)
  {\textbf{Fuentes}\\{\scriptsize TPS y archivos}};
\node[caja, text width=1.75cm, minimum height=1.15cm] (etl) at (-3.75,0)
  {\textbf{Staging / ETL}};
\node[clave, text width=1.75cm, minimum height=1.15cm] (dw) at (-1.25,0)
  {\textbf{Data Warehouse}};
\node[caja, text width=2.0cm, minimum height=1.15cm] (modelos) at (1.45,0)
  {\textbf{Análisis y modelos}};
\node[caja, text width=1.75cm, minimum height=1.15cm] (tableros) at (4.1,0)
  {\textbf{Tableros}\\{\scriptsize web e iPhone}};
\node[persona, text width=1.75cm, minimum height=1.15cm] (usuarios) at (6.55,0)
  {\textbf{Usuarios}};
\draw[fl] (fuentes) -- (etl);
\draw[fl] (etl) -- (dw);
\draw[fl] (dw) -- (modelos);
\draw[fl] (modelos) -- (tableros);
\draw[fl] (tableros) -- (usuarios);
\node[banda, text width=13.2cm, minimum height=0.75cm] at (0.15,-2.0)
  {\textbf{Gobernanza y seguridad}};
""", capt)


def _tabla_er(nombre, filas, ancho="3.3cm", estilo="caja"):
    """Contenido de una caja tipo tabla: encabezado y atributos (PK/FK marcados)."""
    cuerpo = r"\\[-1pt]".join(rf"{{\scriptsize {f}}}" for f in filas)
    return rf"\begin{{minipage}}{{{ancho}}}\centering\textbf{{{nombre}}}\par\vspace{{1pt}}\hrule\vspace{{2pt}}\raggedright {cuerpo}\end{{minipage}}"


def estrella_completa(capt):
    """Modelo estrella con atributos reales del esquema y relaciones 1:N."""
    pk = lambda t: rf"\underline{{\textbf{{{t}}}}} \textcolor{{acento}}{{PK}}"
    izq = [
        ("dim\\_tiempo", [pk("tiempo\\_key"), "mes, nombre\\_mes", "semestre, año"], 3.2),
        ("dim\\_cliente", [pk("cliente\\_key"), "customer\\_id", "full\\_name, gender", "city, country", "loyalty\\_tier\\_name", "registration\\_date"], 0),
        ("dim\\_metodo\\_pago", [pk("metodo\\_pago\\_key"), "payment\\_method\\_name"], -3.2),
    ]
    der = [
        ("dim\\_producto", [pk("producto\\_key"), "product\\_id, sku\\_code", "product\\_name, brand", "category\\_name", "department, is\\_active"], 3.0),
        ("dim\\_proveedor", [pk("proveedor\\_key"), "supplier\\_id", "company\\_name, country", "credit\\_limit", "payment\\_terms"], 0),
        ("dim\\_tienda", [pk("tienda\\_key"), "store\\_id, store\\_name", "store\\_type, region", "square\\_footage"], -3.0),
    ]
    fk = lambda t: rf"{t} \textcolor{{acento}}{{FK}}"
    hecho = [pk("venta\\_key"), "sale\\_id, sale\\_detail\\_id",
             fk("tiempo\\_key"), fk("cliente\\_key"), fk("producto\\_key"), fk("proveedor\\_key"),
             fk("tienda\\_key"), fk("empleado\\_key"), fk("metodo\\_pago\\_key"),
             r"\textit{quantity, unit\_price, unit\_cost}", r"\textit{sales\_amount, cost\_amount}", r"\textit{gross\_margin}"]
    c = [rf"\node[clave, inner sep=5pt] (f) at (0,0) {{{_tabla_er('fact\\_ventas', hecho, '3.9cm')}}};"]
    for lado, lista, x in (("w", izq, -5.9), ("e", der, 5.9)):
        for i, (n, filas, y) in enumerate(lista):
            nm = f"{lado}{i}"
            c.append(rf"\node[caja, inner sep=4pt] ({nm}) at ({x},{y}) {{{_tabla_er(n, filas, '3.2cm')}}};")
            borde_dim, borde_f = ("east", "west") if lado == "w" else ("west", "east")
            c.append(rf"\draw[line width=0.8pt, color=tinta!70] ({nm}.{borde_dim}) -- ++({0.55 if lado=='w' else -0.55},0) |- (f.{borde_f} |- 0,{y*0.55});")
            c.append(rf"\node[font=\scriptsize\bfseries, color=acento, anchor=south] at ([xshift={4 if lado=='w' else -4}pt]{nm}.{borde_dim}) {{1}};")
            c.append(rf"\node[font=\scriptsize\bfseries, color=acento, anchor=south] at ([xshift={-6 if lado=='w' else 6}pt]f.{borde_f} |- 0,{y*0.55}) {{N}};")
    c.append(rf"\node[caja, inner sep=4pt] (s) at (0,-5.3) {{{_tabla_er('dim\\_empleado', [pk('empleado\\_key'), 'staff\\_id, staff\\_name', 'job\\_title, hire\\_date', 'is\\_full\\_time'], '3.2cm')}}};")
    c.append(r"\draw[line width=0.8pt, color=tinta!70] (s.north) -- (f.south);")
    c.append(r"\node[font=\scriptsize\bfseries, color=acento, anchor=west] at ([yshift=4pt]s.north) {1};")
    c.append(r"\node[font=\scriptsize\bfseries, color=acento, anchor=west] at ([yshift=-7pt]f.south) {N};")
    return _fig("\n".join(c), capt)


def arquitectura_capas(capt):
    """Arquitectura BI por capas, de abajo (fuentes) hacia arriba (usuarios), con gobernanza transversal."""
    capas = [  # (nombre, [componentes], estilo)
        ("Usuarios", ["Gerente general", "Compras", "Administrador"], "persona"),
        ("Presentación", ["Tableros web por rol", "Aplicación iPhone", "UMA (consultas en lenguaje natural)"], "caja"),
        ("Análisis y modelos", ["KPIs y calidad", "Estadística y regresión", "Finanzas y RFM", "Optimización (PL)"], "caja"),
        ("Data Warehouse", ["Dimensiones (7)", "fact\\_ventas", "Hechos complementarios", "Registro de decisiones"], "clave"),
        ("Integración (ETL)", ["Extracción incremental", "Validación de reglas", "Rechazos y advertencias", "Carga y bitácora"], "caja"),
        ("Fuentes", ["Ventas TPS", "Clientes", "Productos y categorías", "Proveedores, tiendas, personal"], "caja"),
    ]
    c, y, ancho = [], 0.0, 12.2
    for i, (nombre, comps, est) in enumerate(capas):
        yy = -i * 1.55
        c.append(rf"\node[banda, minimum width={ancho}cm, minimum height=1.2cm] (L{i}) at (0,{yy}) {{}};")
        c.append(rf"\node[font=\scriptsize\bfseries, color=oscuro, anchor=west, text width=2.1cm] at (L{i}.west) {{{nombre}}};")
        n = len(comps)
        w = (ancho - 2.5) / n
        for j, comp in enumerate(comps):
            x = -ancho / 2 + 2.35 + w * (j + 0.5)
            c.append(rf"\node[{est}, text width={w-0.35:.2f}cm, minimum height=0.75cm, font=\scriptsize] at ({x:.2f},{yy}) {{{comp}}};")
        if i:
            c.append(rf"\draw[<-, line width=1pt, color=acento] (L{i-1}.south) -- (L{i}.north);")
    c.append(rf"\node[draw=oscuro, line width=0.8pt, fill=crema!60, rounded corners=3pt, minimum width=1.2cm, minimum height={1.55*5+1.2:.2f}cm] (G) at ({ancho/2+0.85},{-1.55*2.5}) {{}};")
    c.append(r"\node[rotate=90, font=\scriptsize\bfseries, color=oscuro, align=center] at (G) {Gobernanza y seguridad\\[-1pt]roles · permisos mínimos · bitácora · trazabilidad};")
    return _fig("\n".join(c), capt)


def flujo_etl(capt):
    """Flujo del proceso ETL con ruta de rechazo."""
    return _fig(r"""
\node[caja, text width=2.0cm, minimum height=1.1cm] (a) at (0,0) {\textbf{Extraer}\\{\scriptsize solo filas nuevas}};
\node[caja, text width=2.0cm, minimum height=1.1cm] (b) at (2.9,0) {\textbf{Dimensión}\\{\scriptsize actualizar (MERGE)}};
\node[caja, text width=2.0cm, minimum height=1.1cm] (c) at (5.8,0) {\textbf{Validar}\\{\scriptsize claves y reglas}};
\node[clave, text width=2.0cm, minimum height=1.1cm] (d) at (9.3,0) {\textbf{Hechos}\\{\scriptsize cargar fact\_ventas}};
\node[caja, text width=2.0cm, minimum height=1.1cm] (e) at (12.2,0) {\textbf{Bitácora}\\{\scriptsize registrar la carga}};
\node[caja, text width=2.6cm, minimum height=1.1cm, draw=acento] (r) at (5.8,-2.4) {\textbf{etl\_rechazos}\\{\scriptsize motivo y acción}};
\draw[fl] (a) -- (b); \draw[fl] (b) -- (c); \draw[fl] (c) -- node[above, font=\scriptsize]{válida} (d); \draw[fl] (d) -- (e);
\draw[fl, color=acento] (c) -- node[left, font=\scriptsize]{con problema} (r);
\draw[fl, color=acento, dashed] (r.east) -| node[pos=0.75, right, font=\scriptsize, align=left]{si es advertencia,\\igual se carga} (d.south);
""", capt)


def ciclo_decision(capt):
    """Ciclo de seguimiento de decisiones (Simon aplicado), en dos filas con flechas rectas."""
    arriba = [("KPI o alerta", "detecta la brecha"), ("Análisis", "explica el patrón"), ("Alternativas", "VAN, riesgo, facilidad")]
    abajo = [("Cierre", "meta vs. resultado"), ("Ejecución", "mediciones registradas"), ("Decisión", "responsable, meta, plazo")]
    c = []
    for i, (t, s_) in enumerate(arriba):
        c.append(rf"\node[caja, text width=2.6cm, minimum height=1.0cm] (a{i}) at ({i*4.0},0) {{\textbf{{{t}}}\\{{\scriptsize {s_}}}}};")
    for i, (t, s_) in enumerate(abajo):
        est = "clave" if t == "Decisión" else "caja"
        c.append(rf"\node[{est}, text width=2.6cm, minimum height=1.0cm] (b{i}) at ({i*4.0},-2.2) {{\textbf{{{t}}}\\{{\scriptsize {s_}}}}};")
    c += [r"\draw[fl, color=acento] (a0) -- (a1);", r"\draw[fl, color=acento] (a1) -- (a2);", r"\draw[fl, color=acento] (a2) -- (b2);",
          r"\draw[fl, color=acento] (b2) -- (b1);", r"\draw[fl, color=acento] (b1) -- (b0);",
          r"\draw[fl, color=acento] (b0) -- node[left, font=\scriptsize, align=right]{el resultado\\vuelve a ser\\evidencia} (a0);"]
    return _fig("\n".join(c), capt)


def simon(capt):
    """Fases de Simon y las fases del proyecto que las cubren."""
    fases = [("Inteligencia", "¿qué pasa y por qué?", "Fases 1 y 2"), ("Diseño", "¿qué opciones hay?", "Fases 3 y 4"),
             ("Elección", "¿cuál conviene?", "Fase 5"), ("Implementación", "¿funcionó?", "Fase 6")]
    c = []
    for i, (t, q, f) in enumerate(fases):
        c.append(rf"\node[caja, text width=2.85cm, minimum height=1.1cm] (s{i}) at ({i*3.5},0) {{\textbf{{{t}}}\\{{\scriptsize {q}}}}};")
        c.append(rf"\node[clave, text width=2.7cm, font=\scriptsize] (f{i}) at ({i*3.5},-1.45) {{{f}}};")
        c.append(rf"\draw[line width=0.8pt, color=tinta!50, dashed] (s{i}) -- (f{i});")
        if i:
            c.append(rf"\draw[fl] (s{i-1}) -- (s{i});")
    c.append(r"\draw[fl, color=acento] (s3.north) -- ++(0,0.45) -| node[pos=0.25, above, font=\scriptsize]{el resultado alimenta una nueva decisión} (s0.north);")
    return _fig("\n".join(c), capt)
