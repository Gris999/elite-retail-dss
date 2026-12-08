// Genera informe/Presentacion_Elite_Retail.pptx
// Ejecutar: NODE_PATH=<carpeta con pptxgenjs>/node_modules node informe/generar_ppt.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const IMG = path.join(__dirname, "latex", "img");
const im = (f) => path.join(IMG, f);

const NAVY = "14213D", GOLD = "C9A227", TEAL = "2A9D8F", RED = "C0392B", LIGHT = "F3F5F9", INK = "1F2A44", MUTED = "5B6478", WHITE = "FFFFFF";
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "Elite Retail UK - Sistema de Soporte a Decisiones";
pres.author = "Grupo Elite Retail";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

pres.defineSlideMaster({
  title: "CONTENIDO", background: { color: WHITE },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontFace: "Cambria", fontSize: 32, bold: true, color: NAVY, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "Elite Retail UK · Sistemas para el Soporte a la Toma de Decisiones", options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: MUTED, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: MUTED, align: "right" },
});
pres.defineSlideMaster({ title: "OSCURO", background: { color: NAVY }, objects: [] });

const tx = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, fontFace: "Calibri", color: INK, fontSize: 16, margin: 0 }, o));
const card = (s, x, y, w, h, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill || LIGHT }, line: { color: fill || LIGHT } });
const circ = (s, x, y, d, label, fill) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill || GOLD }, line: { color: fill || GOLD } });
  tx(s, label, { x, y, w: d, h: d, align: "center", valign: "middle", bold: true, color: WHITE, fontSize: d > 0.6 ? 18 : 14 });
};
const titulo = (s, t) => s.addText(t, { placeholder: "title" });
const nueva = (sec) => pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
// imagen ajustada a una caja, centrada
const foto = (s, f, pw, ph, x, y, w, h) => {
  const r = Math.min(w / pw, h / ph); const W = pw * r, H = ph * r;
  s.addImage({ path: im(f), x: x + (w - W) / 2, y: y + (h - H) / 2, w: W, h: H });
};

// 1 PORTADA --------------------------------------------------------------
pres.addSection({ title: "Inicio" });
let s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Inicio" });
foto(s, "logo_ficct.png", 236, 298, 0.7, 0.6, 0.9, 1.1);
tx(s, "UAGRM · FICCT · Sistemas para el Soporte a la Toma de Decisiones", { x: 1.8, y: 0.85, w: 10, h: 0.5, color: "C9D3E6", fontSize: 16 });
tx(s, "Elite Retail UK", { x: 0.7, y: 2.2, w: 12, h: 1.1, fontFace: "Cambria", fontSize: 54, bold: true, color: WHITE });
tx(s, "Un sistema que convierte un millón de ventas en decisiones", { x: 0.7, y: 3.3, w: 12, h: 0.7, fontSize: 26, italic: true, color: GOLD });
tx(s, [
  { text: "Alaca Pedro · Viveros Chávez Rodrigo Edgar · Fernández José Alberto", options: { breakLine: true } },
  { text: "Docente: Ing. Jesús Bautista · Gestión II-2026" },
], { x: 0.7, y: 5.4, w: 12, h: 0.9, color: "C9D3E6", fontSize: 16 });
s.addNotes("Presentación del grupo y del tema. Una frase: la empresa tenía muchos datos pero no los usaba para decidir; hicimos un sistema que sí lo permite.");

// 2 PROBLEMA -------------------------------------------------------------
pres.addSection({ title: "Problema" });
s = nueva("Problema"); titulo(s, "El problema: muchos datos, pocas decisiones");
const stats = [
  ["96,2 %", "de las ventas tiene al menos un error en los datos de origen", RED],
  ["25 %", "de lo que se vende viene de clientes que están dejando de comprar", GOLD],
  ["10,8 %", "de las ventas son de productos marcados como inactivos", TEAL],
];
stats.forEach(([n, t, c], i) => {
  const x = 0.6 + i * 4.1; card(s, x, 1.6, 3.8, 3.0);
  tx(s, n, { x: x + 0.3, y: 1.85, w: 3.2, h: 1.2, fontFace: "Cambria", fontSize: 54, bold: true, color: c });
  tx(s, t, { x: x + 0.3, y: 3.1, w: 3.2, h: 1.3, fontSize: 16, color: INK, valign: "top" });
});
tx(s, "Elite Retail: 20 tiendas en el Reino Unido, £ 8.622 M en ventas, 1.000.000 de ventas y 100.000 clientes. Los gerentes decidían con planillas sueltas y sin saber si los números eran confiables.",
  { x: 0.6, y: 5.0, w: 12.1, h: 1.2, fontSize: 18, color: MUTED });
s.addNotes("Contar el caso. Tres datos que asustan: casi todas las ventas tienen algún error de datos, un cuarto de las ventas viene de clientes en riesgo, y se venden productos que figuran como inactivos. El problema de fondo: no había un lugar único y confiable para decidir.");

// 3 QUÉ HICIMOS (DSS) ----------------------------------------------------
pres.addSection({ title: "Solución" });
s = nueva("Solución"); titulo(s, "La solución: un DSS para quien decide");
tx(s, "DSS = sistema que no decide solo: ordena los datos, prueba alternativas y le muestra al gerente cuál conviene.", { x: 0.6, y: 1.35, w: 12.1, h: 0.6, fontSize: 18, italic: true, color: MUTED });
const comps = [
  ["1", "Datos", "Data Warehouse en estrella: los datos limpios y en un solo lugar"],
  ["2", "Modelos", "Estadística, VAN y TIR, programación lineal, cartera óptima e IA"],
  ["3", "Conocimiento", "UMA, asistente con IA que responde preguntas con los datos reales"],
  ["4", "Interfaz", "Web por rol, app de iPhone y voz"],
];
comps.forEach(([n, a, b], i) => {
  const x = 0.6 + i * 3.1; card(s, x, 2.3, 2.85, 3.4);
  circ(s, x + 0.25, 2.55, 0.75, n, i % 2 ? TEAL : GOLD);
  tx(s, a, { x: x + 0.25, y: 3.5, w: 2.4, h: 0.5, fontFace: "Cambria", fontSize: 22, bold: true, color: NAVY });
  tx(s, b, { x: x + 0.25, y: 4.05, w: 2.4, h: 1.5, fontSize: 15, valign: "top" });
});
tx(s, "Usuarios: gerente (decide), compras (proveedores y precios) y administrador (que el sistema funcione).", { x: 0.6, y: 6.0, w: 12.1, h: 0.5, fontSize: 16, color: INK });
s.addNotes("Explicar qué es un DSS con las 4 partes clásicas (Sprague): datos, modelos, conocimiento e interfaz. Solo lo usan quienes deciden: gerente, compras y administrador.");

// 4 CÓMO TRABAJAMOS ------------------------------------------------------
s = nueva("Solución"); titulo(s, "Cómo lo hicimos: 6 fases con Kimball y CRISP-DM");
const fases = [["1", "Diagnóstico", "qué falla y qué medir"], ["2", "Datos", "ETL y modelo estrella"], ["3", "Análisis", "estadística y regresiones"], ["4", "Finanzas", "VAN, TIR y mercado"], ["5", "Optimización", "cartera y presupuesto"], ["6", "Sistema", "web, iPhone e IA"]];
fases.forEach(([n, a, b], i) => {
  const x = 0.6 + i * 2.07;
  circ(s, x + 0.55, 1.75, 0.9, n, i < 2 ? NAVY : i < 5 ? TEAL : GOLD);
  if (i < 5) s.addShape(pres.shapes.LINE, { x: x + 1.55, y: 2.2, w: 1.0, h: 0, line: { color: "B8C0D0", width: 2, endArrowType: "triangle" } });
  tx(s, a, { x, y: 2.85, w: 2.0, h: 0.45, align: "center", bold: true, fontSize: 17, color: NAVY });
  tx(s, b, { x, y: 3.3, w: 2.0, h: 0.7, align: "center", fontSize: 14, color: MUTED });
});
card(s, 0.6, 4.4, 5.9, 2.2); card(s, 6.8, 4.4, 5.9, 2.2);
tx(s, [{ text: "Kimball", options: { bold: true, fontSize: 20, color: NAVY, breakLine: true } }, { text: "Método para armar el almacén de datos: una tabla de hechos (las ventas) rodeada de tablas que la describen (cliente, producto, tienda, fecha…).", options: { fontSize: 15 } }], { x: 0.9, y: 4.6, w: 5.3, h: 1.9, valign: "top" });
tx(s, [{ text: "CRISP-DM", options: { bold: true, fontSize: 20, color: NAVY, breakLine: true } }, { text: "Ciclo para analizar datos: entender el negocio → entender los datos → prepararlos → modelar → evaluar → poner en uso.", options: { fontSize: 15 } }], { x: 7.1, y: 4.6, w: 5.3, h: 1.9, valign: "top" });
s.addNotes("Las 6 fases siguen la plantilla del docente. Kimball guía cómo construimos el almacén de datos; CRISP-DM guía el análisis. Cada fase usa una materia distinta de la carrera.");

// 5 DATOS -----------------------------------------------------------------
pres.addSection({ title: "Fases" });
s = nueva("Fases"); titulo(s, "Fases 1 y 2: datos limpios en un solo lugar");
const flujo = [["Sistema de ventas", "TPS original, con errores", MUTED], ["ETL", "copia, revisa y limpia cada noche (02:00)", TEAL], ["Data Warehouse", "modelo estrella listo para analizar", NAVY]];
flujo.forEach(([a, b, c], i) => {
  const x = 0.6 + i * 4.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 3.6, h: 1.6, rectRadius: 0.12, fill: { color: c }, line: { color: c } });
  tx(s, [{ text: a, options: { bold: true, fontSize: 20, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: x + 0.2, y: 1.7, w: 3.2, h: 1.4, color: WHITE, align: "center", valign: "middle" });
  if (i < 2) s.addShape(pres.shapes.LINE, { x: x + 3.65, y: 2.4, w: 0.5, h: 0, line: { color: GOLD, width: 3, endArrowType: "triangle" } });
});
const nums = [["1.000.000", "ventas cargadas"], ["≈ 33 s", "dura la carga completa"], ["1.223.572", "errores anotados, no borrados"], ["7 + 1", "dimensiones + tabla de ventas"]];
nums.forEach(([n, t], i) => {
  const x = 0.6 + i * 3.1;
  tx(s, n, { x, y: 3.75, w: 2.9, h: 0.8, fontFace: "Cambria", fontSize: 34, bold: true, color: i === 2 ? RED : NAVY });
  tx(s, t, { x, y: 4.55, w: 2.9, h: 0.5, fontSize: 15, color: MUTED });
});
tx(s, "ETL = Extraer, Transformar y Cargar. Si se ejecuta dos veces no duplica nada. Los errores (vendedor de otra tienda, venta antes del alta del cliente, producto inactivo) se guardan en una tabla para que la empresa los corrija.", { x: 0.6, y: 5.4, w: 12.1, h: 1.2, fontSize: 16 });
s.addNotes("Fase 1: diagnóstico, encontramos los errores. Fase 2: el ETL los detecta y los anota en etl_rechazos sin borrar ventas. El almacén usa el modelo estrella de Kimball.");

// 6 ANÁLISIS --------------------------------------------------------------
s = nueva("Fases"); titulo(s, "Fase 3: qué dicen los números");
foto(s, "01_ventas_mensuales.png", 1050, 476, 0.6, 1.4, 7.6, 3.45);
const hall = [
  ["El tamaño de la tienda no explica la venta", "más m² no vende más (p = 0,573)"],
  ["Ventas parejas todo el año", "solo febrero baja: tiene menos días"],
  ["Poca variación", "solo 3 % de un mes a otro"],
  ["20 % de clientes = 31 % de la venta", "pocos clientes sostienen mucho"],
];
hall.forEach(([a, b], i) => {
  const y = 1.4 + i * 1.3; card(s, 8.5, y, 4.2, 1.15);
  tx(s, [{ text: a, options: { bold: true, fontSize: 15, color: NAVY, breakLine: true } }, { text: b, options: { fontSize: 14, color: MUTED } }], { x: 8.7, y: y + 0.1, w: 3.9, h: 0.95, valign: "middle" });
});
tx(s, "Regresión = fórmula que mide cuánto influye una cosa en otra. p mayor a 0,05 = la influencia no es real.", { x: 0.6, y: 5.2, w: 7.6, h: 0.9, fontSize: 14, italic: true, color: MUTED });
s.addNotes("Explicar la regresión en simple. La sorpresa: agrandar tiendas no sirve; lo que mueve la venta es la temporada.");

// 7 CLIENTES RFM ------------------------------------------------------------
s = nueva("Fases"); titulo(s, "Clientes: quién compra y quién se está yendo");
foto(s, "06_rfm.png", 910, 476, 5.2, 1.4, 7.5, 4.0);
tx(s, "RFM = qué tan Reciente, qué tan Frecuente y cuánto Monto compra cada cliente.", { x: 0.6, y: 1.4, w: 4.3, h: 0.9, fontSize: 16, italic: true, color: MUTED });
[["24.516", "Campeones: 33 % de la venta", TEAL], ["20.679", "En riesgo: eran buenos, ya no vienen (25 % de la venta)", RED]].forEach(([n, t, c], i) => {
  const y = 2.55 + i * 1.9; card(s, 0.6, y, 4.3, 1.7);
  tx(s, n, { x: 0.85, y: y + 0.1, w: 3.9, h: 0.8, fontFace: "Cambria", fontSize: 38, bold: true, color: c });
  tx(s, t, { x: 0.85, y: y + 0.9, w: 3.9, h: 0.7, fontSize: 15, valign: "top" });
});
s.addNotes("Con RFM separamos a los clientes en grupos. El grupo en riesgo es grande y vale un cuarto de la venta: recuperarlo es la alternativa que más conviene.");

// 8 FINANZAS ---------------------------------------------------------------
s = nueva("Fases"); titulo(s, "Fase 4: cinco alternativas, cuál rinde más");
s.addChart(pres.charts.BAR, [{ name: "VAN (£ M)", labels: ["Fidelidad", "Proveedores 100→40", "Validar en caja", "Reactivar clientes"], values: [0.17, 3.67, 5.08, 2.33] }], {
  x: 0.6, y: 1.4, w: 7.2, h: 4.4, barDir: "bar", chartColors: [TEAL], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 13, dataLabelColor: INK,
  catAxisLabelFontSize: 14, valAxisLabelFontSize: 11, catAxisLabelColor: INK, valAxisLabelColor: MUTED, valGridLine: { color: "E3E7EE", size: 0.5 }, catGridLine: { style: "none" },
  showLegend: false, showTitle: true, title: "Valor actual neto a 3 años (£ millones, tasa 12 %)", titleFontSize: 14, titleColor: NAVY, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri",
});
card(s, 8.2, 1.4, 4.5, 4.4);
tx(s, [
  { text: "VAN", options: { bold: true, color: NAVY, fontSize: 17 } }, { text: ": cuánto gana hoy la empresa, descontando el tiempo.", options: { breakLine: true } },
  { text: "TIR", options: { bold: true, color: NAVY, fontSize: 17 } }, { text: ": la rentabilidad anual del proyecto.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Mejor puntaje: Reactivar clientes (4,74 de 5): TIR 53,5 %, se paga en 1,4 años.", options: { bold: true, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Cerrar la tienda menos productiva por m² pierde £ 387 M: descartada.", options: { color: RED } },
], { x: 8.45, y: 1.6, w: 4.0, h: 4.0, fontSize: 15, valign: "top" });
tx(s, "Puntaje = 50 % VAN + 25 % riesgo bajo + 25 % facilidad.", { x: 0.6, y: 6.0, w: 12, h: 0.5, fontSize: 14, italic: true, color: MUTED });
s.addNotes("Validar en caja da más VAN, pero Reactivar clientes gana en el puntaje porque es barata, rápida y de poco riesgo. Cerrar la tienda es muy mala idea.");

// 9 OPTIMIZACIÓN ------------------------------------------------------------
s = nueva("Fases"); titulo(s, "Fase 5: la mejor combinación con £ 12 M");
card(s, 0.6, 1.5, 6.0, 4.6, NAVY);
tx(s, "Modelo 1 · Cartera de proyectos", { x: 0.9, y: 1.7, w: 5.4, h: 0.5, bold: true, fontSize: 18, color: GOLD });
tx(s, "£ 7,41 M", { x: 0.9, y: 2.3, w: 5.4, h: 1.1, fontFace: "Cambria", fontSize: 54, bold: true, color: WHITE });
tx(s, "de VAN invirtiendo £ 11 M en Reactivar clientes + Validar en caja. Ninguna otra mezcla dentro de £ 12 M rinde más.", { x: 0.9, y: 3.45, w: 5.4, h: 1.4, fontSize: 16, color: WHITE, valign: "top" });
tx(s, "Programación entera: el modelo prueba todas las combinaciones de sí/no.", { x: 0.9, y: 5.05, w: 5.4, h: 0.9, fontSize: 14, italic: true, color: "C9D3E6" });
card(s, 6.9, 1.5, 5.8, 4.6);
tx(s, "Modelo 2 · Presupuesto de promoción", { x: 7.2, y: 1.7, w: 5.2, h: 0.5, bold: true, fontSize: 18, color: TEAL });
s.addChart(pres.charts.BAR, [{ name: "Margen neto (£)", labels: ["Reparto igual", "Reparto óptimo"], values: [247600, 255400] }], {
  x: 7.1, y: 2.2, w: 5.4, h: 2.7, barDir: "col", chartColors: ["B8C0D0", TEAL], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", dataLabelFontSize: 13, dataLabelColor: INK,
  catAxisLabelFontSize: 14, catAxisLabelColor: INK, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, valAxisMinVal: 0, catAxisLabelFontFace: "Calibri",
});
tx(s, "£ 500.000 de promoción: ponerlo en Electrónica, Hogar y Juguetes deja £ 7.800 más que repartir igual.", { x: 7.2, y: 5.0, w: 5.2, h: 1.0, fontSize: 15, valign: "top" });
s.addNotes("Programación lineal = encontrar el mejor reparto respetando límites. Modelo 1 elige proyectos; modelo 2 reparte la promoción.");

// 10 RIESGO Y MERCADO ------------------------------------------------------
s = nueva("Fases"); titulo(s, "¿Y si las cosas salen mal? Escenarios y mercado");
s.addChart(pres.charts.BAR, [{ name: "Margen vs. base (%)", labels: ["Pesimista", "Base", "Optimista"], values: [-9.1, 0, 4.7] }], {
  x: 0.6, y: 1.4, w: 5.8, h: 4.2, barDir: "col", chartColors: [RED, "B8C0D0", TEAL], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", dataLabelFontSize: 14, dataLabelColor: INK,
  catAxisLabelFontSize: 14, catAxisLabelColor: INK, valAxisLabelColor: MUTED, valAxisLabelFontSize: 11, valGridLine: { color: "E3E7EE", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
  catAxisLabelPos: "low", showTitle: true, title: "Cambio del margen según el escenario (%)", titleFontSize: 14, titleColor: NAVY, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri",
});
card(s, 6.8, 1.4, 5.9, 4.2);
tx(s, [
  { text: "Lo que más mueve el margen es el precio:", options: { bold: true, color: NAVY, breakLine: true } },
  { text: "si el precio cambia 10 %, el margen cambia 13,4 %.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Concentración (índice HHI):", options: { bold: true, color: NAVY, breakLine: true } },
  { text: "proveedores 104 → no dependemos de ninguno.", options: { breakLine: true } },
  { text: "tipo de tienda 3.448 → los supermercados pesan mucho (40 %).", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "HHI: menos de 1.500 = repartido; más de 2.500 = concentrado.", options: { italic: true, color: MUTED } },
], { x: 7.1, y: 1.6, w: 5.4, h: 3.9, fontSize: 15, valign: "top" });
s.addNotes("Pesimista: vende 5 % menos, precio 2 % menos, costo 5 % más → el margen cae 9,1 %. El precio es la palanca más sensible. Con el HHI vemos dónde hay concentración.");

// 11 SISTEMA WEB ------------------------------------------------------------
pres.addSection({ title: "Sistema" });
s = nueva("Sistema"); titulo(s, "Fase 6: el sistema web");
foto(s, "web_resumen.jpg", 800, 503, 0.6, 1.4, 7.4, 4.65);
const roles = [["Gerente", "Resumen, Clientes, Decisiones, Análisis, Calidad", NAVY], ["Compras", "Proveedores y Precios", TEAL], ["Administrador", "Estado del sistema", GOLD]];
roles.forEach(([a, b, c], i) => {
  const y = 1.4 + i * 1.25; card(s, 8.3, y, 4.4, 1.05);
  circ(s, 8.45, y + 0.2, 0.65, a[0], c);
  tx(s, [{ text: a, options: { bold: true, fontSize: 16, color: NAVY, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: 9.25, y: y + 0.08, w: 3.35, h: 0.9, valign: "middle" });
});
tx(s, "Cada uno entra con su usuario y ve solo lo suyo. Contraseñas cifradas, bloqueo tras 5 intentos y conexión segura (HTTPS).", { x: 8.3, y: 5.2, w: 4.4, h: 1.2, fontSize: 14, color: MUTED, valign: "top" });
s.addNotes("Demo en vivo si hay tiempo: entrar como gerente, ver el resumen, registrar una decisión (aprobar → medir → cerrar).");

// 12 iPHONE ----------------------------------------------------------------
s = nueva("Sistema"); titulo(s, "La app de iPhone");
foto(s, "ios_resumen.jpg", 436, 941, 0.6, 1.35, 2.6, 5.4);
foto(s, "ios_decisiones.jpg", 436, 941, 3.4, 1.35, 2.6, 5.4);
const ios = [["Los mismos datos", "lee del mismo servidor que la web"], ["Se conecta sola", "busca el servidor en el Wi-Fi de casa o en el hotspot"], ["Segura", "guarda la sesión en el Llavero del iPhone y verifica el certificado"], ["Habla", "Siri y UMA en 3D para preguntar con la voz"]];
ios.forEach(([a, b], i) => {
  const y = 1.4 + i * 1.3; circ(s, 6.6, y + 0.15, 0.6, String(i + 1), i % 2 ? TEAL : GOLD);
  tx(s, [{ text: a, options: { bold: true, fontSize: 17, color: NAVY, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: 7.4, y, w: 5.3, h: 1.0, valign: "middle" });
});
s.addNotes("La app está hecha en SwiftUI (el lenguaje de Apple). Muestra gráficos, exporta a CSV y tiene a UMA en 3D.");

// 13 IA EN EL SISTEMA --------------------------------------------------------
pres.addSection({ title: "Inteligencia artificial" });
s = nueva("Inteligencia artificial"); titulo(s, "La IA dentro del sistema");
const ia = [
  ["Pronóstico", "16,5 %", "de error vs. 24,5 % sin modelo. Predice enero a marzo 2026 con la temporada de un minorista real del Reino Unido.", TEAL],
  ["Riesgo de abandono", "21.741", "clientes con alto riesgo. Experimental: aprendido con datos reales (UCI), no se confirma en Elite.", GOLD],
  ["Ventas raras", "4.991", "líneas sospechosas de 1.000.000 (£ 25,8 M) para revisar a mano.", RED],
];
ia.forEach(([a, n, b, c], i) => {
  const x = 0.6 + i * 3.15; card(s, x, 1.4, 2.95, 3.5);
  tx(s, a, { x: x + 0.2, y: 1.55, w: 2.6, h: 0.45, bold: true, fontSize: 17, color: NAVY });
  tx(s, n, { x: x + 0.2, y: 2.0, w: 2.6, h: 0.8, fontFace: "Cambria", fontSize: 36, bold: true, color: c });
  tx(s, b, { x: x + 0.2, y: 2.85, w: 2.6, h: 1.95, fontSize: 14, valign: "top" });
});
card(s, 10.1, 1.4, 2.6, 3.5, NAVY);
tx(s, [{ text: "UMA", options: { bold: true, fontSize: 26, color: GOLD, fontFace: "Cambria", breakLine: true } }, { text: "asistente que entiende preguntas en español, busca el dato real y responde con voz.", options: { fontSize: 14, color: WHITE } }], { x: 10.3, y: 1.6, w: 2.2, h: 3.1, valign: "top" });
tx(s, "Herramientas: Python con scikit-learn (modelos), Gemini o Ollama (el modelo de lenguaje de UMA). UMA no inventa: solo responde con las consultas que su rol permite.", { x: 0.6, y: 5.25, w: 12.1, h: 1.0, fontSize: 15, color: MUTED });
s.addNotes("Usamos datos externos reales (UCI Online Retail II) porque el dataset oficial es sintético y no tiene patrones reales. Somos honestos: el modelo de abandono no funciona con los datos de Elite, por eso dice experimental.");

// 15 RECOMENDACIONES --------------------------------------------------------
pres.addSection({ title: "Cierre" });
s = nueva("Cierre"); titulo(s, "Lo que recomendamos a Elite Retail");
const rec = [["Reactivar a los 20.679 clientes en riesgo", "campaña y CRM, £ 3 M, se paga en 1,4 años"], ["Validar en caja", "que el vendedor sea de la tienda y el producto esté activo"], ["Promoción donde rinde", "Electrónica, Hogar y Juguetes primero"], ["No cerrar tiendas por tamaño", "el m² no explica la venta"], ["Cuidar el precio", "es lo que más mueve el margen"]];
rec.forEach(([a, b], i) => {
  const y = 1.4 + i * 1.02; circ(s, 0.6, y + 0.08, 0.65, String(i + 1), i < 2 ? GOLD : TEAL);
  tx(s, [{ text: a + "  ", options: { bold: true, color: NAVY } }, { text: b, options: { color: MUTED } }], { x: 1.5, y, w: 11.2, h: 0.8, fontSize: 18, valign: "middle" });
});
s.addNotes("Las dos primeras son la cartera elegida por el modelo de optimización.");

// 16 CIERRE ----------------------------------------------------------------
s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Cierre" });
tx(s, "En resumen", { x: 0.7, y: 0.7, w: 12, h: 0.8, fontFace: "Cambria", fontSize: 36, bold: true, color: WHITE });
[["Datos", "confiables y en un solo lugar"], ["Decisión", "con números: VAN, TIR y optimización"], ["Acceso", "web, iPhone y voz con IA"]].forEach(([a, b], i) => {
  const x = 0.7 + i * 4.1;
  tx(s, a, { x, y: 2.0, w: 3.8, h: 0.8, fontFace: "Cambria", fontSize: 32, bold: true, color: GOLD });
  tx(s, b, { x, y: 2.8, w: 3.8, h: 1.0, fontSize: 18, color: WHITE, valign: "top" });
});
tx(s, "¿Preguntas?  ·  Ahora, la demostración", { x: 0.7, y: 5.0, w: 12, h: 0.9, fontSize: 30, italic: true, color: "C9D3E6" });
s.addNotes("Cerrar con las tres ideas y pasar a la demo: web como gerente, UMA respondiendo una pregunta, iPhone.");

pres.writeFile({ fileName: path.join(__dirname, "Presentacion_Elite_Retail.pptx") }).then((f) => console.log("listo:", f));
