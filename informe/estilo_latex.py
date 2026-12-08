"""Estilo común de los documentos del proyecto (informe, guía de defensa y guía del proyecto).
Diseño pedido por el grupo: barra lateral en la portada, barra inferior y figuras en cada página,
letra Merriweather (serif) e índice con puntos guía. Colores del proyecto: naranja Elite Retail."""

INTEGRANTES = [("Alaca Pedro", "222007281"), ("Viveros Chávez Rodrigo Edgar", "222010371"), ("Fernández José Alberto", "222008301")]
MATERIA = "Sistemas para el Soporte a la Toma de Decisiones"
DOCENTE = "Ing. Jesús Bautista"
GESTION = "Gestión II-2026"


def preambulo(clase="report"):
    return r"""\documentclass[11pt,a4paper,oneside]{CLASE}
\usepackage{merriweather}
\usepackage[spanish,es-noshorthands,es-tabla]{babel}
\usepackage[top=2.4cm,bottom=3.4cm,left=2.6cm,right=2.4cm]{geometry}
\usepackage[table]{xcolor}\usepackage{graphicx,booktabs,tabularx,float,caption,enumitem,tikz,eso-pic,array,colortbl}\usetikzlibrary{positioning,arrows.meta,fit}
\usepackage{amsmath}\usepackage{newunicodechar}\newunicodechar{β}{\ensuremath{\beta}}\newunicodechar{Σ}{\ensuremath{\Sigma}}\newunicodechar{α}{\ensuremath{\alpha}}\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{μ}{\ensuremath{\mu}}\newunicodechar{χ}{\ensuremath{\chi}}\newunicodechar{ε}{\ensuremath{\varepsilon}}\usepackage[hidelinks]{hyperref}
\definecolor{acento}{HTML}{C2410C}\definecolor{oscuro}{HTML}{9A3412}\definecolor{claro}{HTML}{FB923C}
\definecolor{suave}{HTML}{FDBA74}\definecolor{crema}{HTML}{FED7AA}\definecolor{tinta}{HTML}{1C1917}
% --- barra inferior y figuras de la esquina, en TODAS las páginas ---
\newcommand{\decoracion}{\begin{tikzpicture}[remember picture,overlay]
  \fill[claro]  ([xshift=-6.4cm,yshift=0.75cm]current page.south east) -- ([xshift=-4.4cm,yshift=2.75cm]current page.south east) -- ([xshift=-4.4cm,yshift=0.75cm]current page.south east) -- cycle;
  \fill[suave]  ([xshift=-4.4cm,yshift=0.75cm]current page.south east) rectangle ([xshift=-2.3cm,yshift=2.75cm]current page.south east);
  \fill[claro!85]([xshift=-2.3cm,yshift=0.75cm]current page.south east) rectangle ([yshift=2.75cm]current page.south east);
  \fill[suave!70]([xshift=-2.3cm,yshift=2.75cm]current page.south east) -- ([yshift=0.95cm]current page.south east) -- ([yshift=2.75cm]current page.south east) -- cycle;
  \fill[acento] ([xshift=4.2cm]current page.south west) rectangle ([yshift=0.75cm]current page.south east);
  \node[text=white,font=\small\bfseries,anchor=west] at ([xshift=4.6cm,yshift=0.38cm]current page.south west) {\ifnum\value{page}>1 \thepage\fi};
\end{tikzpicture}}
\newcommand{\barralateral}{\begin{tikzpicture}[remember picture,overlay]
  \fill[oscuro] (current page.south west) rectangle ([xshift=1.9cm]current page.north west);
\end{tikzpicture}}
\AddToShipoutPictureBG{\decoracion}
\pagestyle{empty}\makeatletter\let\ps@plain\ps@empty\makeatother
\usepackage{titlesec}
\titleformat{\chapter}[display]{\bfseries\color{tinta}}{\color{acento}\large\MakeUppercase{\chaptertitlename}\ \thechapter}{4pt}{\LARGE}
\titleformat{\section}{\bfseries\large\color{tinta}}{\color{acento}\thesection}{8pt}{}
\titleformat{\subsection}{\bfseries\color{tinta}}{\color{acento}\thesubsection}{8pt}{}
\titlespacing*{\chapter}{0pt}{0pt}{18pt}
\assignpagestyle{\chapter}{empty}
% --- índice con el estilo del ejemplo: capítulos en negrita y mayúsculas, puntos guía ---
\usepackage[titles]{tocloft}\addto\captionsspanish{\renewcommand{\contentsname}{\texorpdfstring{\hfill Índice\hfill\null}{Índice}}\renewcommand{\listfigurename}{\texorpdfstring{\hfill Índice de figuras\hfill\null}{Figuras}}\renewcommand{\listtablename}{\texorpdfstring{\hfill Índice de tablas\hfill\null}{Tablas}}}
\renewcommand{\cfttoctitlefont}{\centering\LARGE\bfseries}\renewcommand{\cftloftitlefont}{\centering\LARGE\bfseries}\renewcommand{\cftlottitlefont}{\centering\LARGE\bfseries}\setlength{\cftbeforetoctitleskip}{0pt}
\renewcommand{\cftchapfont}{\bfseries}\renewcommand{\cftchappagefont}{\bfseries}
\renewcommand{\cftchapleader}{\bfseries\cftdotfill{1.2}}\renewcommand{\cftdotsep}{1.2}
\setlength{\cftbeforechapskip}{7pt}\setlength{\cftbeforesecskip}{2pt}\setlength{\cftsecindent}{1.6em}\setlength{\cftsubsecindent}{3.4em}
\renewcommand{\cftsecfont}{\normalsize}\renewcommand{\cftsubsecfont}{\small}\renewcommand{\cftsubsecpagefont}{\small}
\captionsetup{font=small,labelfont={bf,color=acento}}
\setlist{itemsep=2pt,topsep=4pt}
\graphicspath{{img/}}
\setlength{\parskip}{5pt}\setlength{\parindent}{0pt}
\renewcommand{\arraystretch}{1.25}\setlength{\emergencystretch}{3em}\let\oldus\_\renewcommand{\_}{\oldus\allowbreak}
\newcommand{\caja}[1]{\begin{center}\fcolorbox{acento}{crema!35}{\parbox{0.92\linewidth}{\vspace{3pt}#1\vspace{3pt}}}\end{center}}
\begin{document}
""".replace("CLASE", clase)


def portada(titulo, subtitulo=""):
    filas = "\n".join(rf"\cellcolor{{crema}}{('\\textbf{Integrantes}' if i == 0 else '')} & {n} & {r}\\\hline" for i, (n, r) in enumerate(INTEGRANTES))
    return r"""\begin{titlepage}\AddToShipoutPictureBG*{\barralateral}
\newgeometry{left=3.2cm,right=2.4cm,top=2.2cm,bottom=3.4cm}\centering
{\large\bfseries UNIVERSIDAD AUTÓNOMA GABRIEL RENÉ MORENO\\[2pt] FACULTAD DE INGENIERÍA EN CIENCIAS DE LA\\[2pt] COMPUTACIÓN Y TELECOMUNICACIONES}\\[14pt]
\includegraphics[width=4.6cm]{logo_ficct.png}\\[18pt]
{\large\bfseries\MakeUppercase{%s}}\\[6pt]
{\normalsize\bfseries\color{acento} %s}\\[22pt]
\arrayrulecolor{tinta}\setlength{\arrayrulewidth}{0.6pt}
\begin{tabular}{|>{\columncolor{crema}}p{3.2cm}|p{9.2cm}|}\hline
\textbf{Materia} & %s\\\hline
\textbf{Docente} & %s\\\hline
\end{tabular}\\[14pt]
\begin{tabular}{|p{3.2cm}|p{6.6cm}|p{2.2cm}|}\hline
%s
\end{tabular}
\vfill
{\large\bfseries Santa Cruz -- Bolivia}\\[3pt]{%s}
\restoregeometry
\end{titlepage}
""" % (titulo, subtitulo, MATERIA, DOCENTE, filas, GESTION)
