"""Figuras dibujadas directo en LaTeX (TikZ): misma letra y colores del documento.
Cada función devuelve el bloque figure completo con su caption."""

ESTILOS = r"""font=\small, >=Stealth,
  caja/.style={draw=tinta!70, line width=0.8pt, fill=gray!6, rounded corners=3pt, align=center, inner sep=5pt},
  clave/.style={draw=acento, line width=1pt, fill=crema!45, rounded corners=3pt, align=center, inner sep=5pt},
  persona/.style={draw=oscuro, line width=0.8pt, fill=oscuro, text=white, rounded corners=8pt, align=center, inner sep=5pt},
  externo/.style={draw=tinta!50, line width=0.8pt, dashed, fill=white, rounded corners=3pt, align=center, inner sep=5pt},
  limite/.style={draw=acento!70, line width=0.8pt, dashed, rounded corners=6pt, inner sep=14pt},
  fl/.style={->, line width=0.8pt, color=tinta!75},
  et/.style={font=\scriptsize, text=tinta!75, fill=white, inner sep=1.5pt}"""


def _fig(cuerpo, capt):
    return rf"""\begin{{figure}}[H]\centering
\begin{{tikzpicture}}[{ESTILOS}]
{cuerpo}
\end{{tikzpicture}}
\caption{{{capt}}}\end{{figure}}"""


def arquitectura(capt):
    return _fig(r"""
\node[caja, minimum width=2.4cm, minimum height=1.3cm] (tps) at (0,0) {\textbf{TPS}\\{\footnotesize ventas en}\\{\footnotesize SQL Server}};
\node[caja, minimum width=2.4cm, minimum height=1.3cm] (etl) at (3.3,0) {\textbf{ETL}\\{\footnotesize valida y marca}\\{\footnotesize cada noche}};
\node[clave, minimum width=2.4cm, minimum height=1.3cm] (dw) at (6.6,0) {\textbf{Data}\\\textbf{Warehouse}\\{\footnotesize estrella}};
\node[caja, minimum width=2.4cm, minimum height=1.3cm] (app) at (9.9,0) {\textbf{Aplicación}\\{\footnotesize web e iPhone}\\{\footnotesize 3 roles}};
\node[persona, minimum width=2.4cm, minimum height=1.1cm] (dec) at (9.9,-2.4) {\textbf{Decisión}\\{\footnotesize compras $\to$ gerente}};
\node[clave, minimum width=5.6cm, minimum height=1.1cm] (ret) at (3.3,-2.4) {\textbf{Retroalimentación}\\{\footnotesize la decisión se mide con los datos nuevos}};
\draw[fl] (tps) -- (etl); \draw[fl] (etl) -- (dw); \draw[fl] (dw) -- (app);
\draw[fl] (app) -- (dec);
\draw[fl, color=acento] (dec) -- (ret);
\draw[fl, color=acento] (ret.west) -| (tps.south);
\node[et, below=1pt of etl.south] {bitácora y rechazos};
""", capt)


def estrella(capt):
    dims = [("dim\\_tiempo", 90), ("dim\\_tienda", 38), ("dim\\_producto", -14), ("dim\\_proveedor", -66),
            ("dim\\_empleado", -114), ("dim\\_cliente", -166), ("dim\\_metodo\\_pago", 142)]
    cuerpo = [r"\node[clave, minimum width=3.4cm, minimum height=1.5cm] (f) at (0,0) {\textbf{fact\_ventas}\\{\footnotesize cantidad, precio,}\\{\footnotesize costo, margen}};"]
    for i, (n, a) in enumerate(dims):
        cuerpo.append(rf"\node[caja, minimum width=2.9cm, minimum height=0.8cm] (d{i}) at ({a}:4.0cm and 2.9cm) {{\textbf{{{n}}}}};")
        cuerpo.append(rf"\draw[line width=0.8pt, color=tinta!60] (f) -- (d{i});")
    cuerpo.append(r"\node[externo, minimum width=4.6cm, anchor=north] at (0,-3.7) {\textbf{Hechos agregados en este proyecto}\\{\footnotesize fact\_inventario, fact\_devoluciones, fact\_metas}\\{\footnotesize comparten las mismas dimensiones}};")
    return _fig("\n".join(cuerpo), capt)


def c4_contexto(capt):
    return _fig(r"""
\node[persona, text width=3cm] (c) at (-4.4,3) {\textbf{Jefe de compras}\\{\scriptsize [Persona]}\\{\footnotesize proveedores y precios}};
\node[persona, text width=3cm] (g) at (0,3) {\textbf{Gerente general}\\{\scriptsize [Persona]}\\{\footnotesize decide y mide}};
\node[persona, text width=3cm] (a) at (4.4,3) {\textbf{Administrador}\\{\scriptsize [Persona]}\\{\footnotesize cargas y calidad}};
\node[clave, text width=11.4cm, minimum height=1.5cm] (s) at (0,0) {\textbf{Sistema de soporte a decisiones Elite Retail}\\{\scriptsize [Sistema de software]}\\{\footnotesize integra las ventas, mide la calidad y muestra tableros por rol}};
\node[externo, text width=4.6cm] (t) at (-3.4,-3.2) {\textbf{TPS de ventas}\\{\scriptsize [Sistema externo]}\\{\footnotesize registra las ventas de las tiendas}};
\node[externo, text width=4.6cm] (k) at (3.4,-3.2) {\textbf{Kaggle}\\{\scriptsize [Sistema externo]}\\{\footnotesize dataset oficial del caso}};
\draw[fl] (c.south) -- node[et]{usa (HTTPS)} (c.south |- s.north);
\draw[fl] (g) -- node[et]{usa (HTTPS)} (s);
\draw[fl] (a.south) -- node[et]{usa (HTTPS)} (a.south |- s.north);
\draw[fl] (t.north) -- node[et]{lee ventas (SQL)} (t.north |- s.south);
\draw[fl] (k) -- node[et]{carga inicial (CSV)} (t);
""", capt)


def c4_contenedores(capt):
    return _fig(r"""
\node[caja, text width=3cm] (spa) at (-5,0) {\textbf{Web / iPhone}\\{\scriptsize [JS, SwiftUI]}\\{\footnotesize pantallas por rol}};
\node[caja, text width=3cm] (px) at (0,0) {\textbf{Proxy}\\{\scriptsize [Caddy 2]}\\{\footnotesize HTTPS}};
\node[clave, text width=3cm] (api) at (5,0) {\textbf{API web}\\{\scriptsize [Python, Flask]}\\{\footnotesize datos por rol, UMA}};
\node[caja, text width=3cm] (etl) at (-5,-3.4) {\textbf{ETL}\\{\scriptsize [Python]}\\{\footnotesize carga incremental}};
\node[clave, text width=3cm] (dw) at (0,-3.4) {\textbf{Data Warehouse}\\{\scriptsize [SQL Server]}\\{\footnotesize estrella y bitácora}};
\node[caja, text width=3cm] (an) at (5,-3.4) {\textbf{Análisis}\\{\scriptsize [Python]}\\{\footnotesize regresiones, RFM, PL}};
\node[limite, fit=(spa)(api)(etl)(an)] (lim) {};
\node[anchor=south west, font=\footnotesize\bfseries, text=acento] at (lim.north west) {Sistema Elite Retail};
\node[persona, text width=3cm] (u) at (-5,3) {\textbf{Usuarios}\\{\footnotesize gerente, compras, administrador}};
\node[externo, text width=3cm] (tps) at (-5,-6.6) {\textbf{TPS de ventas}\\{\scriptsize [SQL Server, externo]}};
\draw[fl] (u) -- node[et]{usa} (spa);
\draw[fl] (spa) -- node[et, above]{HTTPS} (px);
\draw[fl] (px) -- node[et, above]{HTTP} (api);
\draw[fl] (api.south) -- ++(0,-1.1) -| node[et, pos=0.25, above]{consulta (SQL)} (dw.north);
\draw[fl] (an) -- node[et, above]{SQL} (dw);
\draw[fl] (etl) -- node[et, above]{carga} (dw);
\draw[fl] (tps) -- node[et]{lee ventas nuevas} (etl);
""", capt)


def c4_componentes(capt):
    return _fig(r"""
\node[clave, text width=3cm] (seg) at (-5,0) {\textbf{Seguridad}\\{\scriptsize seguridad.py}\\{\footnotesize sesión, rol, CSRF}};
\node[caja, text width=3cm] (tab) at (0,0) {\textbf{Tableros}\\{\scriptsize servidor.py}\\{\footnotesize KPIs por rol}};
\node[caja, text width=3cm] (dec) at (5,0) {\textbf{Decisiones}\\{\scriptsize servidor.py}\\{\footnotesize aprobar y medir}};
\node[caja, text width=3cm] (uma) at (0,-2.8) {\textbf{UMA}\\{\scriptsize uma.py}\\{\footnotesize asistente IA}};
\node[caja, text width=3cm] (db) at (5,-2.8) {\textbf{Acceso a datos}\\{\scriptsize Q() y db()}};
\node[limite, fit=(seg)(dec)(uma)(db)] (lim) {};
\node[anchor=south west, font=\footnotesize\bfseries, text=acento] at (lim.north west) {API web [Flask]};
\node[caja, text width=3cm] (spa) at (-5,2.8) {\textbf{Web / iPhone}};
\node[externo, text width=3cm] (dw) at (5,-5.8) {\textbf{Data Warehouse}\\{\scriptsize [SQL Server]}};
\draw[fl] (spa) -- node[et]{HTTPS} (seg);
\draw[fl] (seg) -- (tab); \draw[fl] (tab) -- (dec);
\draw[fl] (tab) -- (uma);
\draw[fl] (dec) -- (db);
\draw[fl] (uma) -- (db);
\draw[fl] (db) -- node[et]{SQL} (dw);
""", capt)
