// Genera TODOS los diagramas UML 2.5 / C4 de Elite Retail en Enterprise Architect (COM, JScript).
// Fuente de verdad: docs/DIAGRAMAS.md (inventario con evidencia). Mismos nombres en todos los diagramas.
// Uso (Windows/CrossOver):  cscript //nologo ea_build.js     (el archivo debe estar en ASCII: los acentos van como \uXXXX)
var DIR = "C:\\elite\\";
var r = new ActiveXObject("EA.Repository"); r.OpenFile(DIR + "elite.qea");
var root = r.Models.GetAt(0); root.Name = "Elite Retail UK - Sistema de soporte a decisiones"; root.Update();
function log(s){ WScript.Echo(s); }
var P; // paquete actual
function pkg(n){ P = root.Packages.AddNew(n, ""); P.Update(); root.Packages.Refresh(); return P; }
function el(n, t, st){ var e = P.Elements.AddNew(n, t); if (st) e.Stereotype = st; e.Update(); return e; }
function dia(n, t){ var d = P.Diagrams.AddNew(n, t); d.Update(); return d; }
function put(d, e, l, t, w, h){ var o = d.DiagramObjects.AddNew("l="+l+";r="+(l+w)+";t="+(-t)+";b="+(-(t+h))+";", ""); o.ElementID = e.ElementID; o.Update(); return o; }
function nuevo(d, n, t, st, l, tp, w, h){ var e = el(n, t, st); put(d, e, l, tp, w, h); return e; }
function con(a, b, tipo, nombre, st){ var c = a.Connectors.AddNew(nombre || "", tipo); c.SupplierID = b.ElementID; if (st) c.Stereotype = st; c.Update(); return c; }
function mult(c, ori, des){ c.ClientEnd.Cardinality = ori; c.ClientEnd.Update(); c.SupplierEnd.Cardinality = des; c.SupplierEnd.Update(); c.Update(); }
function save(d, f){ d.Update(); r.ReloadDiagram(d.DiagramID); r.GetProjectInterface().PutDiagramImageToFile(d.DiagramGUID, DIR + f + ".png", 1); log("ok " + f); }
function nota(d, texto, l, t, w, h){ var n = el(texto, "Note"); n.Notes = texto; n.Update(); put(d, n, l, t, w, h); return n; }
function attr(e, n, tipo, vis){ var a = e.Attributes.AddNew(n, tipo); a.Visibility = vis || "Private"; a.Update(); }
function op(e, n, tipo, vis, st){ var m = e.Methods.AddNew(n, tipo); m.Visibility = vis || "Public"; if (st) m.Stereotype = st; m.Update(); return m; }
var NL = "\r\n";

// ============ 1. CASOS DE USO ============
pkg("01 Casos de uso"); var d = dia("Casos de uso", "Use Case");
nuevo(d, "Sistema de soporte a decisiones Elite Retail", "Boundary", "", 230, 15, 480, 800);
var A = {}, U = {};
var izq = [["Jefe de compras",130],["Gerente general",380],["Administrador",660]];
for (var i in izq){ A[izq[i][0]] = nuevo(d, izq[i][0], "Actor", "", 70, izq[i][1], 40, 70); }
A.prog = nuevo(d, "Programador de tareas (cron)", "Actor", "", 800, 665, 40, 70);
var cus = [["CU06","Analizar proveedores y categor\u00edas",260,50],["CU09","Consultar modelos estad\u00edsticos",260,115],
  ["CU08","Preguntar a UMA (asistente IA)",260,180],["CU01","Consultar resumen y KPIs",260,245],["CU02","Consultar clientes y segmentos",260,310],
  ["CU07","Consultar calidad de datos",260,375],["CU03","Evaluar alternativas de decisi\u00f3n",260,440],
  ["CU04","Aprobar y medir una decisi\u00f3n",260,505],["CU05","Cambiar estado de una decisi\u00f3n",260,570],
  ["CU10","Ejecutar carga ETL",260,670],["CU11","Revisar bit\u00e1cora y control de calidad",260,735],["CU12","Validar sesi\u00f3n y rol",500,600]];
for (var i in cus){ var c = cus[i]; U[c[0]] = nuevo(d, c[0] + " " + c[1], "UseCase", "", c[2], c[3], 190, 50); }
var rel = [["Jefe de compras","CU06"],["Jefe de compras","CU09"],["Jefe de compras","CU08"],
  ["Gerente general","CU01"],["Gerente general","CU02"],["Gerente general","CU07"],["Gerente general","CU03"],["Gerente general","CU04"],["Gerente general","CU05"],["Gerente general","CU08"],["Gerente general","CU09"],
  ["Administrador","CU10"],["Administrador","CU11"],["Administrador","CU08"]];
for (var i in rel) con(A[rel[i][0]], U[rel[i][1]], "Association");
con(A.prog, U["CU10"], "Association");
var inc = ["CU04","CU05","CU10"]; for (var i in inc) con(U[inc[i]], U["CU12"], "Dependency", "", "include");
nota(d, "Un DSS es para quien decide: solo gerente (estrat\u00e9gico), compras (t\u00e1ctico) y administrador (t\u00e9cnico)." + NL + "Cada rol ve solo lo suyo (sin herencia). Ventas, conteos y devoluciones se registran en el TPS.", 720, 60, 230, 120);
nota(d, "El cron de la Mac ejecuta la carga cada noche:" + NL + "0 2 * * * etl/cron_etl.sh", 740, 560, 200, 60);
save(d, "uml_casos_uso");

// ============ 2. DESPLIEGUE ============
pkg("02 Despliegue"); d = dia("Despliegue (docker compose, verificado en la Mac)", "Deployment");
var pc = nuevo(d, "Equipo del usuario (PC o Mac)", "Device", "device", 20, 60, 230, 170);
var nav = nuevo(d, "Navegador web (Chrome / Safari)", "ExecutionEnvironment", "executionEnvironment", 35, 105, 200, 110);
nuevo(d, "SPA: index.html, app.js, app.css" + NL + "Tabler 1.0 + Chart.js 4.4", "Artifact", "artifact", 45, 150, 180, 55);
var cel = nuevo(d, "Celular del usuario (Android / iPhone)", "Device", "device", 20, 290, 230, 170);
var nav2 = nuevo(d, "Navegador (Chrome / Safari)", "ExecutionEnvironment", "executionEnvironment", 35, 335, 200, 110);
nuevo(d, "SPA (misma app, vista responsive)", "Artifact", "artifact", 45, 380, 180, 50);
var mac = nuevo(d, "Mac del desarrollador (macOS)", "Device", "device", 290, 20, 520, 580);
var dock = nuevo(d, "Docker Desktop (red interna de compose)", "ExecutionEnvironment", "executionEnvironment", 305, 60, 490, 420);
var cad = nuevo(d, "caddy  [caddy:2]  :443 HTTPS / :80", "ExecutionEnvironment", "executionEnvironment", 320, 100, 210, 90);
nuevo(d, "Caddyfile  (/ y /api \u2192 app:8800)", "Artifact", "artifact", 330, 140, 190, 40);
var app = nuevo(d, "app  [python:3.12-slim]  :8800", "ExecutionEnvironment", "executionEnvironment", 320, 210, 210, 255);
nuevo(d, "servidor.py (Flask 3.1)", "Artifact", "artifact", 330, 250, 190, 35);
nuevo(d, "static/ (SPA)", "Artifact", "artifact", 330, 290, 190, 35);
nuevo(d, "etl_elite_retail.py", "Artifact", "artifact", 330, 330, 190, 35);
nuevo(d, "analisis/resultados.json", "Artifact", "artifact", 330, 370, 190, 35);
nuevo(d, "usuario sin privilegios: elite", "Artifact", "artifact", 330, 410, 190, 35);
var sqlc = nuevo(d, "elite_mssql  [SQL Server 2022]  :1433 (:14333 en la Mac)", "ExecutionEnvironment", "executionEnvironment", 550, 100, 230, 200);
nuevo(d, "TPS_Elite_Retail", "Artifact", "database", 565, 160, 200, 50);
nuevo(d, "DW_Elite_Retail_Destino", "Artifact", "database", 565, 230, 200, 50);
var cron = nuevo(d, "cron de macOS (02:00)", "ExecutionEnvironment", "executionEnvironment", 305, 495, 230, 90);
nuevo(d, "etl/cron_etl.sh", "Artifact", "artifact", 320, 540, 200, 38);
var venv = nuevo(d, "Python 3.12 venv", "ExecutionEnvironment", "executionEnvironment", 550, 495, 245, 90);
nuevo(d, "etl_elite_retail.py, analisis.py," + NL + "cargar_tps_oficial.py, preparar_base.py", "Artifact", "artifact", 560, 540, 225, 38);
var kag = nuevo(d, "Kaggle (dataset Elite Retail)", "Node", "external", 880, 600, 170, 80);
var gh = nuevo(d, "GitHub (repositorio + Actions)", "Node", "external", 870, 150, 170, 80);
con(nav, cad, "Association", "HTTPS :443");
con(cad, app, "Association", "HTTP :8800");
con(app, sqlc, "Association", "TDS :1433 (app_elite / etl_elite)");
con(venv, sqlc, "Association", "TDS :14333");
con(cron, venv, "Dependency", "ejecuta");
con(nav2, cad, "Association", "HTTPS :443 (Wi-Fi)");
con(kag, venv, "Dependency", "HTTPS (opcional)");
con(mac, gh, "Dependency", "HTTPS: git push / CI");
save(d, "uml_despliegue");

// ============ 3. PAQUETES EN 4 CAPAS ============
pkg("03 Paquetes"); d = dia("Paquetes en 4 capas", "Package");
var capas = [["Capa espec\u00edfica de la aplicaci\u00f3n", "subsystem", ["Tableros por rol","Registro en tienda","ETL Elite Retail","An\u00e1lisis y modelos","Frontend SPA"]],
  ["Capa general de la aplicaci\u00f3n", "subsystem", ["Autenticaci\u00f3n y sesi\u00f3n","Seguridad","Configuraci\u00f3n","Bit\u00e1cora y calidad"]],
  ["Capa intermedia", "middleware", ["Flask 3.1, Werkzeug","pandas, numpy","statsmodels, scipy","pymssql 2.4","Tabler, Chart.js"]],
  ["Capa de software del sistema", "system software", ["SQL Server 2022","Docker / Caddy 2","Python 3.12","macOS / Linux (contenedor)"]]];
var C = [];
for (var i = 0; i < capas.length; i++){
  var y = 20 + i * 170; C.push(nuevo(d, capas[i][0], "Package", capas[i][1], 20, y, 1000, 140));
  for (var j = 0; j < capas[i][2].length; j++) nuevo(d, capas[i][2][j], "Package", "", 35 + j * 196, y + 50, 186, 75);
}
for (var i = 0; i < 3; i++) con(C[i], C[i+1], "Dependency", "", "use");
save(d, "uml_paquetes");

// ============ 4. C4 ============
pkg("04 C4");
// Nivel 1: contexto
d = dia("C4 nivel 1 - Contexto", "Component");
var per = [["Jefe de compras","analiza proveedores y precios"],["Gerente general","decide, aprueba y mide decisiones"],["Administrador","supervisa cargas y calidad"]];
var PP = [];
for (var i = 0; i < per.length; i++) PP.push(nuevo(d, per[i][0] + NL + "[Persona]" + NL + per[i][1], "Actor", "person", 160 + i * 300, 20, 40, 70));
var sis = nuevo(d, "Sistema de soporte a decisiones Elite Retail" + NL + "[Sistema de software: Python, Flask, SQL Server]" + NL + "Integra las ventas, mide la calidad y muestra tableros por rol", "Component", "software system", 300, 230, 400, 130);
var tps = nuevo(d, "Sistema de ventas TPS" + NL + "[Sistema externo: SQL Server; datos de Kaggle]" + NL + "Registra las ventas de las tiendas", "Component", "external system", 60, 450, 330, 110);
var kg = nuevo(d, "Kaggle" + NL + "[Sistema externo]" + NL + "Fuente del dataset oficial del caso", "Component", "external system", 610, 450, 330, 110);
for (var i = 0; i < PP.length; i++) con(PP[i], sis, "Dependency", "usa [HTTPS]");
con(sis, tps, "Dependency", "lee ventas cada carga [TDS/SQL]");
con(kg, tps, "Dependency", "carga inicial del CSV [archivo]");
save(d, "c4_1_contexto");
// Nivel 2: contenedores (zoom del sistema)
d = dia("C4 nivel 2 - Contenedores", "Component");
var usu = nuevo(d, "Usuarios por rol" + NL + "[Persona]", "Actor", "person", 40, 30, 40, 70);
var c4 = {};
c4.spa = nuevo(d, "SPA" + NL + "[HTML, JavaScript, Tabler, Chart.js]" + NL + "Pantallas por rol en el navegador", "Component", "container", 160, 20, 260, 100);
c4.cad = nuevo(d, "Proxy de entrada" + NL + "[Caddy 2]" + NL + "Termina HTTPS y reenv\u00eda a la API", "Component", "container", 480, 20, 260, 100);
c4.api = nuevo(d, "API web" + NL + "[Python 3.12, Flask 3.1]" + NL + "Sirve la SPA y la API /api/v1 por rol", "Component", "container", 480, 190, 260, 100);
c4.etl = nuevo(d, "ETL" + NL + "[Python, pymssql]" + NL + "Carga incremental TPS \u2192 DW con rechazos", "Component", "container", 160, 530, 260, 100);
c4.an = nuevo(d, "An\u00e1lisis" + NL + "[Python, statsmodels, scipy]" + NL + "Regresiones, RFM, matriz y optimizaci\u00f3n", "Component", "container", 800, 360, 260, 100);
c4.res = nuevo(d, "resultados.json" + NL + "[Archivo JSON]" + NL + "Resultados de los modelos", "Component", "container", 800, 190, 260, 100);
c4.dw = nuevo(d, "Data Warehouse" + NL + "[SQL Server 2022]" + NL + "Modelo estrella, bit\u00e1cora y rechazos", "Component", "container", 480, 530, 260, 100);
c4.tps = nuevo(d, "Base TPS" + NL + "[SQL Server 2022, externo al DSS]" + NL + "Ventas, cat\u00e1logo, conteos y decisiones", "Component", "external system", 160, 330, 260, 100);
con(usu, c4.spa, "Dependency", "usa [HTTPS]");
con(c4.spa, c4.cad, "Dependency", "llama la API [JSON/HTTPS :443]");
con(c4.cad, c4.api, "Dependency", "reenv\u00eda [HTTP :8800]");
con(c4.api, c4.dw, "Dependency", "lee [TDS] (app_elite)");
con(c4.api, c4.tps, "Dependency", "registra decisiones [TDS]");
con(c4.api, c4.res, "Dependency", "lee [archivo]");
con(c4.api, c4.etl, "Dependency", "lanza (admin) [subproceso]");
con(c4.etl, c4.tps, "Dependency", "lee ventas nuevas [TDS]");
con(c4.etl, c4.dw, "Dependency", "carga [TDS] (etl_elite)");
con(c4.an, c4.dw, "Dependency", "lee [TDS]");
con(c4.an, c4.res, "Dependency", "escribe [archivo]");
save(d, "c4_2_contenedores");
// Nivel 3: componentes de la API web
d = dia("C4 nivel 3 - Componentes de la API web", "Component");
var k = {};
k.cad = nuevo(d, "Proxy de entrada" + NL + "[Caddy 2]", "Component", "container", 20, 20, 200, 70);
k.seg = nuevo(d, "Filtro de seguridad" + NL + "[Flask before/after_request]" + NL + "CSRF, cabeceras CSP/HSTS, errores {codigo, error}", "Component", "component", 280, 20, 300, 90);
k.aut = nuevo(d, "Autenticaci\u00f3n" + NL + "[login, logout, yo]" + NL + "Sesi\u00f3n, hash PBKDF2, l\u00edmite de intentos", "Component", "component", 650, 20, 300, 90);
k.rol = nuevo(d, "Autorizaci\u00f3n por rol" + NL + "[decorador @rol]" + NL + "401 sin sesi\u00f3n, 403 sin permiso", "Component", "component", 280, 160, 300, 90);
k.tab = nuevo(d, "Tableros" + NL + "[gerente, compras]" + NL + "KPIs, metas, modelos", "Component", "component", 20, 310, 280, 90);
k.reg = nuevo(d, "Decisiones" + NL + "[aprobar, cambiar estado, medir]" + NL + "Valida y guarda en el TPS", "Component", "component", 330, 310, 280, 90);
k.adm = nuevo(d, "Administraci\u00f3n" + NL + "[admin, admin/etl]" + NL + "Bit\u00e1cora y carga manual", "Component", "component", 640, 310, 260, 90);
k.val = nuevo(d, "Validaci\u00f3n" + NL + "[seguridad.py]" + NL + "Decisi\u00f3n, estado y medici\u00f3n", "Component", "component", 640, 450, 260, 90);
k.dat = nuevo(d, "Acceso a datos" + NL + "[Q() con cach\u00e9 de 10 min, pymssql]" + NL + "Consultas parametrizadas", "Component", "component", 330, 450, 280, 90);
k.dw = nuevo(d, "Data Warehouse" + NL + "[SQL Server 2022]", "Component", "container", 200, 600, 200, 70);
k.tps = nuevo(d, "Base TPS" + NL + "[SQL Server 2022]", "Component", "external system", 470, 600, 200, 70);
k.etl = nuevo(d, "ETL" + NL + "[Python]", "Component", "container", 960, 320, 180, 70);
k.res = nuevo(d, "resultados.json" + NL + "[Archivo JSON]", "Component", "container", 20, 460, 200, 70);
con(k.cad, k.seg, "Dependency", "HTTP :8800");
con(k.seg, k.aut, "Dependency", "deja pasar /login");
con(k.seg, k.rol, "Dependency", "pasa el pedido");
con(k.rol, k.tab, "Dependency", "autoriza");
con(k.rol, k.reg, "Dependency", "autoriza");
con(k.rol, k.adm, "Dependency", "autoriza");
con(k.reg, k.val, "Dependency", "valida");
con(k.tab, k.dat, "Dependency", "consulta");
con(k.reg, k.dat, "Dependency", "inserta");
con(k.dat, k.dw, "Dependency", "lee [TDS]");
con(k.dat, k.tps, "Dependency", "lee / inserta [TDS]");
con(k.adm, k.etl, "Dependency", "ejecuta [subproceso]");
con(k.tab, k.res, "Dependency", "lee [archivo]");
save(d, "c4_3_componentes");
// Nivel 4: c\u00f3digo (clases del componente Seguridad/Autenticaci\u00f3n)
d = dia("C4 nivel 4 - C\u00f3digo de seguridad", "Logical");
var lim = nuevo(d, "LimiteIntentos", "Class", "", 40, 40, 300, 170);
attr(lim, "maximo", "int"); attr(lim, "ventana", "int"); attr(lim, "fallos", "dict[str, list[float]]");
op(lim, "bloqueado(clave: str)", "bool"); op(lim, "fallo(clave: str)", "None"); op(lim, "exito(clave: str)", "None");
var ve = nuevo(d, "ValueError", "Class", "", 420, 40, 180, 60);
var ei = nuevo(d, "EntradaInvalida", "Class", "", 420, 170, 180, 60);
var mseg = nuevo(d, "seguridad", "Class", "module", 680, 40, 340, 230);
attr(mseg, "ESTADOS_DECISION", "tuple[str]", "Public"); attr(mseg, "CABECERAS", "dict[str, str]", "Public"); attr(mseg, "USUARIOS_DEMO", "dict", "Public");
op(mseg, "cargar_config(ruta_env, requeridas)", "dict"); op(mseg, "validar_decision(d)", "tuple"); op(mseg, "validar_estado(d)", "tuple[str, str]"); op(mseg, "validar_medicion(d)", "tuple[float, str]");
var msrv = nuevo(d, "servidor", "Class", "module", 40, 300, 400, 230);
attr(msrv, "app", "Flask", "Public"); attr(msrv, "INTENTOS", "LimiteIntentos", "Public"); attr(msrv, "CACHE", "dict", "Public");
op(msrv, "Q(sql, params, name)", "DataFrame"); op(msrv, "db(name)", "Connection"); op(msrv, "rol(*permitidos)", "decorador"); op(msrv, "login()", "Response"); op(msrv, "nueva_decision(u)", "Response"); op(msrv, "_csrf()", "Response | None");
con(ei, ve, "Generalization");
var asc = con(msrv, lim, "Association", "INTENTOS"); mult(asc, "1", "1");
con(msrv, mseg, "Dependency", "", "use");
con(mseg, ei, "Dependency", "", "throws");
save(d, "c4_4_codigo");

// ============ 5. CLASES (modelo l\u00f3gico del DW) ============
pkg("05 Clases"); d = dia("Modelo estrella del DW y control de calidad", "Logical");
function pk(e){ }
function tabla(n, atrs, l, t, w, h){ var e = nuevo(d, n, "Class", "table", l, t, w, h); for (var i = 0; i < atrs.length; i++){ var at = e.Attributes.AddNew(atrs[i][0], atrs[i][1]); at.Visibility = "Private"; if (i == 0) at.Stereotype = "PK"; at.Update(); } return e; }
var fv = tabla("fact_ventas", [["sale_id","bigint"],["fecha_venta","date"],["quantity","int"],["unit_price","decimal"],["unit_cost","decimal"],["sales_amount","decimal"],["gross_margin","decimal"]], 380, 220, 220, 190);
var dims = [["dim_tiempo",[["tiempo_key","int"],["mes","int"],["a\u00f1o","int"]],40,20],["dim_tienda",[["tienda_key","int"],["store_name","nvarchar"],["square_footage","decimal"]],380,20],
  ["dim_producto",[["producto_key","int"],["sku_code","nvarchar"],["is_active","bit"]],720,20],["dim_cliente",[["cliente_key","int"],["customer_id","int"],["loyalty_tier_name","nvarchar"]],40,240],
  ["dim_proveedor",[["proveedor_key","int"],["company_name","nvarchar"]],720,240],["dim_empleado",[["empleado_key","int"],["staff_name","nvarchar"]],40,450],["dim_metodo_pago",[["metodo_pago_key","int"],["payment_method_name","nvarchar"]],380,480]];
var D = {};
for (var i in dims){ var x = dims[i]; D[x[0]] = tabla(x[0], x[1], x[2], x[3], 220, 110); var a = con(fv, D[x[0]], "Association"); mult(a, "0..*", "1"); }
var bit = tabla("etl_bitacora", [["carga_id","int"],["inicio","datetime2"],["fin","datetime2"],["filas_leidas","int"],["filas_cargadas","int"],["filas_rechazadas","int"]], 40, 660, 220, 150);
var rech = tabla("etl_rechazos", [["rechazo_id","bigint"],["clave_origen","bigint"],["motivo","nvarchar"]], 400, 680, 220, 100);
var est = nuevo(d, "EstadoCarga", "Enumeration", "", 70, 860, 160, 100); attr(est, "EN_CURSO", "", "Public"); attr(est, "OK", "", "Public"); attr(est, "ERROR", "", "Public");
var acc = nuevo(d, "AccionCalidad", "Enumeration", "", 760, 690, 160, 80); attr(acc, "RECHAZADA", "", "Public"); attr(acc, "ADVERTENCIA", "", "Public");
var a1 = con(bit, rech, "Aggregation"); mult(a1, "1", "0..*");
var u1 = con(bit, est, "Association", "estado"); mult(u1, "0..*", "1");
var u2 = con(rech, acc, "Association", "accion"); mult(u2, "0..*", "1");
var inv = tabla("fact_inventario", [["conteo_id","int"],["stock_sistema","int"],["stock_contado","int"],["diferencia","int"]], 1000, 20, 220, 120);
var dev = tabla("fact_devoluciones", [["origen_id","bigint"],["quantity","int"],["importe","decimal"],["motivo","nvarchar"]], 1000, 230, 220, 120);
var b1 = con(inv, D["dim_producto"], "Association"); mult(b1, "0..*", "1");
var b2 = con(dev, D["dim_producto"], "Association"); mult(b2, "0..*", "1");
save(d, "uml_clases_dw");

// ============ 6. SECUENCIAS (una por caso de uso principal) ============
pkg("06 Secuencias");
function ll(d, nombres, alto){ var L = []; for (var i = 0; i < nombres.length; i++){ var t = nombres[i][1] || "Sequence"; L.push(nuevo(d, nombres[i][0], t, "", 30 + i * 165, 20, 110, alto)); } return L; }
function msg(d, a, b, txt, y, n){ var c = a.Connectors.AddNew(n + ": " + txt, "Sequence"); c.SupplierID = b.ElementID; c.SequenceNo = n; c.DiagramID = d.DiagramID; c.StartPointY = -y; c.EndPointY = -y; c.Update(); return c; }
function frag(d, tipo, guardas, l, t, w, alturas){ var f = el("", "InteractionFragment"); f.Subtype = tipo; f.Update();
  var h = 0; for (var i = 0; i < guardas.length; i++){ var pa = f.Partitions.AddNew(guardas[i], "Partition"); pa.Size = alturas[i]; h += alturas[i]; } f.Update(); put(d, f, l, t, w, h); return f; }
// 6.1 Iniciar sesi\u00f3n
d = dia("SD1 Iniciar sesi\u00f3n (CU12)", "Sequence");
var L = ll(d, [["Usuario","Actor"],[":SPA"],[":Caddy"],[":ServidorFlask"],[":LimiteIntentos"],[":TPS SQL Server"]], 620);
var n = 1;
msg(d, L[0], L[1], "ingresar(usuario, clave)", 130, n++); msg(d, L[1], L[2], "POST /api/v1/login {usuario, clave}", 160, n++); msg(d, L[2], L[3], "POST /api/v1/login (HTTP :8800)", 190, n++);
msg(d, L[3], L[4], "bloqueado(ip)", 220, n++);
frag(d, 0, ["bloqueado", "no bloqueado"], 180, 256, 840, [32, 277]);
msg(d, L[3], L[2], "429 {codigo, error}", 285, n++);
msg(d, L[3], L[5], "SELECT * FROM usuarios WHERE usuario=%s", 345, n++); msg(d, L[5], L[3], "fila del usuario", 375, n++);
frag(d, 0, ["clave incorrecta", "clave correcta"], 400, 392, 640, [32, 102]);
msg(d, L[3], L[4], "fallo(ip)", 435, n++); msg(d, L[3], L[2], "401 {codigo, error}", 460, n++);
msg(d, L[3], L[4], "exito(ip)", 515, n++); msg(d, L[3], L[3], "crear sesi\u00f3n y token CSRF", 545, n++); msg(d, L[3], L[2], "200 {usuario, rol, csrf}", 575, n++);
msg(d, L[2], L[1], "respuesta (HTTPS)", 615, n++);
save(d, "uml_sec_login");
// 6.2 Aprobar y medir una decision
d = dia("SD2 Aprobar y medir una decisi\u00f3n (CU04)", "Sequence");
L = ll(d, [["Gerente general","Actor"],[":SPA"],[":ServidorFlask"],[":seguridad"],[":DataWarehouse"],[":TPS SQL Server"]], 640); n = 1;
msg(d, L[0], L[1], "aprobar(alternativa, responsable, fecha, KPI, meta)", 130, n++);
msg(d, L[1], L[2], "POST /api/v1/decisiones + X-CSRF-Token", 160, n++);
msg(d, L[2], L[2], "_csrf() y @rol(gerente)", 190, n++);
msg(d, L[2], L[3], "validar_decision(datos)", 225, n++); msg(d, L[3], L[2], "(alternativa, ..., meta)", 255, n++);
frag(d, 0, ["inv\u00e1lido", "v\u00e1lido"], 280, 290, 720, [34, 99]);
msg(d, L[2], L[1], "400 {codigo, error}", 315, n++);
msg(d, L[2], L[4], "valor actual del KPI (\u00faltimo mes)", 370, n++); msg(d, L[4], L[2], "valor inicial", 400, n++);
msg(d, L[2], L[5], "INSERT decisiones + evento Aprobada + medici\u00f3n inicial", 440, n++); msg(d, L[5], L[2], "decision_id", 470, n++);
msg(d, L[2], L[1], "200 {ok, decision_id}", 505, n++);
msg(d, L[1], L[0], "aparece en Seguimiento con su avance", 580, n++);
save(d, "uml_sec_decision");
// 6.3 Carga ETL
d = dia("SD3 Ejecutar carga ETL (CU10)", "Sequence");
L = ll(d, [["Administrador","Actor"],[":ServidorFlask"],[":ETL"],[":TPS SQL Server"],[":DataWarehouse"]], 640); n = 1;
msg(d, L[0], L[1], "POST /api/v1/admin/etl + X-CSRF-Token", 130, n++);
msg(d, L[1], L[2], "subprocess.run(etl_elite_retail.py)", 165, n++);
msg(d, L[2], L[4], "INSERT etl_bitacora (EN CURSO)", 200, n++); msg(d, L[4], L[2], "carga_id", 230, n++);
frag(d, 4, ["cada paso del ETL"], 180, 250, 700, [76]);
msg(d, L[2], L[3], "SELECT ventas con txn_id > \u00faltimo", 290, n++); msg(d, L[2], L[4], "MERGE / INSERT con motivo de rechazo", 330, n++);
frag(d, 0, ["sin error", "excepci\u00f3n"], 180, 331, 700, [29, 28]);
msg(d, L[2], L[4], "UPDATE etl_bitacora SET estado='OK'", 425, n++);
msg(d, L[2], L[4], "UPDATE etl_bitacora SET estado='ERROR', mensaje", 495, n++);
msg(d, L[2], L[1], "c\u00f3digo de salida y texto", 550, n++); msg(d, L[1], L[1], "CACHE.clear()", 580, n++); msg(d, L[1], L[0], "200 {ok, salida}", 615, n++);
save(d, "uml_sec_etl");
// 6.4 Consultar tablero del gerente
d = dia("SD4 Consultar KPIs del gerente (CU07)", "Sequence");
L = ll(d, [["Gerente general","Actor"],[":SPA"],[":ServidorFlask"],[":DataWarehouse"],[":resultados.json"]], 480); n = 1;
msg(d, L[0], L[1], "abrir Resumen", 130, n++); msg(d, L[1], L[2], "GET /api/v1/gerente", 160, n++); msg(d, L[2], L[2], "@rol(gerente)", 190, n++);
frag(d, 1, ["consulta no est\u00e1 en la cach\u00e9 (10 min)"], 180, 223, 520, [69]);
msg(d, L[2], L[3], "SELECT ventas, metas y mercados", 255, n++); msg(d, L[3], L[2], "filas", 290, n++);
msg(d, L[2], L[4], "leer modelos", 345, n++); msg(d, L[4], L[2], "KPIs, regresiones, matriz", 375, n++);
msg(d, L[2], L[1], "200 JSON", 410, n++); msg(d, L[1], L[0], "tablero con gr\u00e1ficos (Chart.js)", 445, n++);
save(d, "uml_sec_gerente");

// ============ 7. M\u00c1QUINAS DE ESTADOS ============
pkg("07 Estados");
function estado(d, n, acciones, l, t, w, h){ var e = el(n, "State"); for (var i in acciones) op(e, acciones[i][1], "", "Public", acciones[i][0]); put(d, e, l, t, w, h); return e; }
function ini(d, l, t){ var e = el(" ", "StateNode"); e.Subtype = 3; e.Update(); put(d, e, l, t, 20, 20); return e; }
function fin(d, l, t){ var e = el(" ", "StateNode"); e.Subtype = 4; e.Update(); put(d, e, l, t, 22, 22); return e; }
function tr(a, b, ev, gu, ac){ var t = a.Connectors.AddNew("", "StateFlow"); t.SupplierID = b.ElementID; if (ev) t.TransitionEvent = ev; if (gu) t.TransitionGuard = gu; if (ac) t.TransitionAction = ac; t.Update(); }
// 7.1 carga ETL (etl_bitacora.estado)
d = dia("ST1 Carga ETL (etl_bitacora.estado)", "Statechart");
var i0 = ini(d, 30, 110), s1 = estado(d, "EN CURSO", [["entry","INSERT etl_bitacora"],["do","ejecutar pasos del ETL"]], 120, 70, 240, 100);
var s2 = estado(d, "OK", [["entry","guardar filas le\u00eddas, cargadas y rechazadas"]], 470, 20, 270, 80), s3 = estado(d, "ERROR", [["entry","guardar mensaje de la excepci\u00f3n"]], 470, 150, 270, 80);
var f1 = fin(d, 820, 110);
tr(i0, s1, "carga solicitada"); tr(s1, s2, "pasos terminados", "sin error", "UPDATE estado='OK'"); tr(s1, s3, "excepci\u00f3n", "", "UPDATE estado='ERROR'"); tr(s2, f1); tr(s3, f1);
save(d, "uml_est_carga");
// 7.2 venta del TPS dentro del ETL
d = dia("ST2 Venta del TPS en el ETL", "Statechart");
i0 = ini(d, 20, 175); var v1 = estado(d, "Le\u00edda", [["entry","copiar a #nuevas"]], 120, 145, 190, 80);
var v2 = estado(d, "Rechazada", [["entry","INSERT etl_rechazos (RECHAZADA)"]], 460, 20, 270, 80);
var v3 = estado(d, "V\u00e1lida", [["do","revisar inconsistencias"]], 460, 270, 220, 80);
var v4 = estado(d, "Con advertencia", [["entry","INSERT etl_rechazos (ADVERTENCIA)"]], 820, 150, 290, 80);
var v5 = estado(d, "Cargada", [["entry","INSERT fact_ventas"]], 820, 400, 230, 80);
var fv1 = fin(d, 860, 50), fv2 = fin(d, 1150, 430);
tr(i0, v1, "leer", "txn_id > \u00faltimo");
tr(v1, v2, "clasificar", "regla de rechazo");
tr(v1, v3, "clasificar", "referencias v\u00e1lidas");
tr(v3, v4, "", "alguna inconsistencia");
tr(v3, v5, "", "sin inconsistencias"); tr(v4, v5, "", "", "cargar marcada"); tr(v2, fv1); tr(v5, fv2);
nota(d, "Reglas de rechazo: cantidad <= 0; producto, cliente, empleado o tienda inexistente." + NL + "Inconsistencias (advertencia): empleado de otra tienda, venta anterior al registro del cliente, producto inactivo." + NL + "Fuente: etl/etl_elite_retail.py (paso clasificar).", 20, 400, 520, 90);
save(d, "uml_est_venta");
// 7.3 acceso de un cliente (sesi\u00f3n + l\u00edmite de intentos por IP)
d = dia("ST3 Acceso a la aplicaci\u00f3n (sesi\u00f3n)", "Statechart");
i0 = ini(d, 30, 130); var a0 = estado(d, "An\u00f3nimo", [], 110, 110, 170, 60);
var a2 = estado(d, "Autenticado", [["entry","crear sesi\u00f3n y token CSRF"],["do","atender pedidos validando @rol y CSRF"],["exit","session.clear()"]], 430, 90, 300, 110);
var a3 = estado(d, "Bloqueado (por IP)", [["do","responder 429"]], 120, 290, 240, 70);
tr(i0, a0);
tr(a0, a2, "login", "clave correcta y no bloqueado", "exito(ip)");
tr(a0, a0, "login", "clave incorrecta", "fallo(ip)");
tr(a0, a3, "login", "5 fallos en 5 min");
tr(a3, a0, "after(5 min)");
tr(a2, a0, "logout o after(8 h)");
save(d, "uml_est_sesion");

// ============ 8. ACTIVIDAD (flujo principal, con carriles) ============
pkg("08 Actividad"); d = dia("AC1 De la tienda a la decisi\u00f3n", "Activity");
var sd = d.SwimlaneDef; sd.Orientation = 0;
sd.Swimlanes.Add("Tienda (caja)", 210); sd.Swimlanes.Add("TPS (SQL Server)", 210); sd.Swimlanes.Add("ETL", 400); sd.Swimlanes.Add("Gerente general", 230); d.Update();
function nd(n, t, l, tp, w, h){ return nuevo(d, n, t, "", l, tp, w, h); }
var s0 = el(" ", "StateNode"); s0.Subtype = 100; s0.Update(); put(d, s0, 95, 50, 20, 20);
var x1 = nd("Registrar venta, conteo o devoluci\u00f3n", "Action", 25, 100, 170, 50);
var x2 = nd("Validar restricciones del TPS", "Action", 230, 100, 170, 50);
var dd1 = nd("", "Decision", 300, 180, 30, 30);
var x3 = nd("Avisar el error en caja", "Action", 25, 175, 170, 45);
var x4 = nd("Guardar en el TPS", "Action", 230, 250, 170, 45);
var x5 = nd("Extraer registros nuevos del TPS", "Action", 445, 250, 220, 45);
var x6 = nd("Clasificar cada venta", "Action", 445, 320, 220, 45);
var dd2 = nd("", "Decision", 540, 395, 30, 30);
var x7 = nd("Registrar RECHAZADA con motivo", "Action", 640, 385, 190, 50);
var x8 = nd("Cargar al DW (marcar ADVERTENCIA si aplica)", "Action", 445, 480, 220, 50);
var mg = nd("", "MergeNode", 540, 575, 30, 30);
var x9 = nd("Registrar la carga en etl_bitacora", "Action", 445, 640, 220, 45);
var x10 = nd("Consultar KPIs y calidad de datos", "Action", 865, 640, 200, 45);
var x11 = nd("Evaluar alternativas (matriz)", "Action", 865, 715, 200, 45);
var x12 = nd("Aprobar y medir la decisi\u00f3n", "Action", 865, 790, 200, 45);
var ff = el(" ", "StateNode"); ff.Subtype = 101; ff.Update(); put(d, ff, 955, 865, 22, 22);
function cf(a, b, g){ var c = con(a, b, "ControlFlow"); if (g){ c.TransitionGuard = g; c.Update(); } }
cf(s0, x1); cf(x1, x2); cf(x2, dd1); cf(dd1, x3, "inv\u00e1lido"); cf(dd1, x4, "v\u00e1lido"); cf(x3, x1); cf(x4, x5, "pr\u00f3xima carga");
cf(x5, x6); cf(x6, dd2); cf(dd2, x7, "regla de rechazo"); cf(dd2, x8, "referencias v\u00e1lidas"); cf(x7, mg); cf(x8, mg); cf(mg, x9); cf(x9, x10); cf(x10, x11); cf(x11, x12); cf(x12, ff);
save(d, "uml_actividad_etl");

// ============ 9. COMPONENTES E INTERFACES ============
pkg("09 Componentes"); d = dia("Componentes e interfaces", "Component");
function comp(n, l, t, w, h){ return nuevo(d, n, "Component", "", l, t, w, h); }
function ofrece(c, n, l, t){ var i = c.EmbeddedElements.AddNew(n, "ProvidedInterface"); i.Update(); put(d, i, l, t, 20, 20); return i; }
function requiere(c, n, l, t){ var i = c.EmbeddedElements.AddNew(" ", "RequiredInterface"); i.Update(); put(d, i, l, t, 20, 20); return i; }
function ensambla(req, of){ var a = req.Connectors.AddNew("", "Assembly"); a.SupplierID = of.ElementID; a.Update(); }
var spa = comp("SPA" + NL + "[navegador]", 20, 60, 170, 100);
var cdy = comp("Proxy de entrada" + NL + "[Caddy 2]", 340, 60, 170, 100);
var api = comp("API web" + NL + "[Flask 3.1]", 660, 60, 190, 110);
var rjs = comp("resultados.json", 1000, 60, 170, 100);
var etl = comp("ETL" + NL + "[Python]", 340, 330, 170, 100);
var sql = comp("SQL Server 2022" + NL + "(TPS y DW)", 660, 330, 190, 100);
var ana = comp("An\u00e1lisis" + NL + "[Python]", 1000, 330, 170, 100);
ensambla(requiere(spa, "HTTPS :443", 180, 100), ofrece(cdy, "HTTPS :443", 330, 100));
ensambla(requiere(cdy, "API REST /api/v1", 500, 100), ofrece(api, "API REST /api/v1", 650, 100));
ensambla(requiere(api, "Resultados", 840, 100), ofrece(rjs, "Resultados", 990, 100));
ensambla(requiere(api, "SQL (TDS :1433)", 745, 160), ofrece(sql, "SQL (TDS :1433)", 745, 320));
ensambla(requiere(etl, "SQL (TDS)", 500, 370), ofrece(sql, "SQL (TDS)", 650, 370));
ensambla(requiere(ana, "SQL  (TDS)", 990, 370), ofrece(sql, "SQL  (TDS)", 840, 370));
ensambla(requiere(api, "Carga ETL", 670, 160), ofrece(etl, "Carga ETL", 425, 320));
con(ana, rjs, "Dependency", "escribe", "");
nota(d, "Puerto de datos (estilo hexagonal): la API solo habla con la base a trav\u00e9s de Q() / db(); cambiar de motor solo toca ese adaptador.", 20, 480, 420, 60);
save(d, "uml_componentes");

r.CloseFile(); r.Exit(); log("fin");
