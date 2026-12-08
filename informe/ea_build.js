// Genera TODOS los diagramas UML 2.5 / C4 de Elite Retail en Enterprise Architect (COM, JScript).
// Fuente de verdad: docs/DIAGRAMAS.md (inventario con evidencia). Mismos nombres en todos los diagramas.
// Uso (Windows/CrossOver):  cscript //nologo ea_build.js     (el archivo debe estar en ASCII: los acentos van como \uXXXX)
var DIR = "C:\\elite\\";
var r = new ActiveXObject("EA.Repository"); r.OpenFile(DIR + "elite.qea");
var root = r.Models.GetAt(0); root.Name = "Elite Retail UK - Sistema de soporte a decisiones"; root.Update();
log("paquetes previos: " + root.Packages.Count);
for (var k = root.Packages.Count - 1; k >= 0; k--) root.Packages.DeleteAt(k, false); root.Packages.Refresh(); log("limpio");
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


// lineas rectas: cada conector del diagrama con estilo ortogonal (horizontal/vertical)
function recto(d, modo){ d.Update(); r.ReloadDiagram(d.DiagramID); d.DiagramLinks.Refresh();
  var ids = {}; for (var i = 0; i < d.DiagramLinks.Count; i++){ var k = d.DiagramLinks.GetAt(i); ids[k.ConnectorID] = 1; k.Style = modo || "Mode=3;TREE=OS;"; k.Update(); }
  for (var o = 0; o < d.DiagramObjects.Count; o++){ var e = r.GetElementByID(d.DiagramObjects.GetAt(o).ElementID);
    for (var c = 0; c < e.Connectors.Count; c++){ var cn = e.Connectors.GetAt(c); if (ids[cn.ConnectorID]) continue; ids[cn.ConnectorID] = 1;
      var l = d.DiagramLinks.AddNew("", ""); l.ConnectorID = cn.ConnectorID; l.Style = modo || "Mode=3;TREE=OS;"; l.Update(); } }
  d.Update(); }
function desplaza(d, c, sx, sy, ex, ey){ d.DiagramLinks.Refresh(); for (var i = 0; i < d.DiagramLinks.Count; i++){ var k = d.DiagramLinks.GetAt(i); if (k.ConnectorID == c.ConnectorID){ k.Style = sx; k.Update(); } } d.Update(); }
// ============ 1. CASOS DE USO ============
pkg("01 Casos de uso"); var d = dia("Casos de uso", "Use Case");
nuevo(d, "Sistema de soporte a decisiones Elite Retail", "Boundary", "", 240, 15, 500, 770);
var A = {}, U = {};
A["Jefe de compras"] = nuevo(d, "Jefe de compras", "Actor", "", 80, 110, 40, 70);
A["Gerente general"] = nuevo(d, "Gerente general", "Actor", "", 80, 400, 40, 70);
A["Administrador"] = nuevo(d, "Administrador", "Actor", "", 830, 660, 40, 70);
A.prog = nuevo(d, "Programador de tareas (cron)", "Actor", "", 830, 470, 40, 70);
var cus = [["CU06","Analizar proveedores y categor\u00edas",270,45],["CU09","Consultar modelos estad\u00edsticos",270,120],
  ["CU08","Preguntar a UMA (asistente IA)",270,195],["CU01","Consultar resumen y KPIs",270,270],["CU02","Consultar clientes y segmentos",270,345],
  ["CU07","Consultar calidad de datos",270,420],["CU03","Evaluar alternativas de decisi\u00f3n",270,495],
  ["CU04","Aprobar y medir una decisi\u00f3n",270,570],["CU05","Cambiar estado de una decisi\u00f3n",270,645],
  ["CU12","Validar sesi\u00f3n y rol",510,605],["CU10","Ejecutar carga ETL",510,470],["CU11","Revisar bit\u00e1cora y control de calidad",510,690]];
for (var i in cus){ var c = cus[i]; U[c[0]] = nuevo(d, c[0] + " " + c[1], "UseCase", "", c[2], c[3], 200, 52); }
var rel = [["Jefe de compras","CU06"],["Jefe de compras","CU09"],["Jefe de compras","CU08"],
  ["Gerente general","CU09"],["Gerente general","CU08"],["Gerente general","CU01"],["Gerente general","CU02"],["Gerente general","CU07"],["Gerente general","CU03"],["Gerente general","CU04"],["Gerente general","CU05"],
  ["Administrador","CU10"],["Administrador","CU11"],["Administrador","CU08"]];
for (var i in rel) con(A[rel[i][0]], U[rel[i][1]], "Association");
con(A.prog, U["CU10"], "Association");
var inc = ["CU04","CU05","CU10"]; for (var i in inc) con(U[inc[i]], U["CU12"], "Dependency", "", "include");
save(d, "uml_casos_uso");

// ============ 2. DESPLIEGUE ============
pkg("02 Despliegue"); d = dia("Despliegue", "Deployment");
var us = nuevo(d, "Equipo del usuario (PC, Mac o iPhone)", "Device", "device", 20, 120, 210, 130);
var nav = nuevo(d, "Navegador web / app de iPhone", "ExecutionEnvironment", "executionEnvironment", 35, 170, 180, 60);
var mac = nuevo(d, "Servidor (Mac con Docker)", "Device", "device", 300, 20, 700, 340);
var cad = nuevo(d, "Caddy 2 (proxy HTTPS)", "ExecutionEnvironment", "executionEnvironment", 320, 155, 180, 70);
var app = nuevo(d, "API web Flask (app)", "ExecutionEnvironment", "executionEnvironment", 560, 155, 180, 70);
var sqlc = nuevo(d, "SQL Server 2022", "ExecutionEnvironment", "executionEnvironment", 800, 70, 180, 240);
nuevo(d, "TPS_Elite_Retail", "Artifact", "database", 815, 120, 150, 60);
nuevo(d, "DW_Elite_Retail_Destino", "Artifact", "database", 815, 220, 150, 60);
var etl = nuevo(d, "ETL nocturno (cron 02:00, Python)", "ExecutionEnvironment", "executionEnvironment", 560, 270, 180, 70);
con(nav, cad, "Association", "HTTPS :443");
con(cad, app, "Association", "HTTP :8800");
con(app, sqlc, "Association", "SQL :1433");
con(etl, sqlc, "Association", "SQL :1433");
recto(d); save(d, "uml_despliegue");

// ============ 3. PAQUETES EN 4 CAPAS ============
pkg("03 Paquetes"); d = dia("Paquetes en 4 capas", "Package");
var capas = [["Capa espec\u00edfica de la aplicaci\u00f3n", "subsystem", ["app/static (web)","ios/UMA (iPhone)","app/servidor.py (tableros y decisiones)","app/uma.py (asistente IA)"]],
  ["Capa general de la aplicaci\u00f3n", "subsystem", ["app/seguridad.py (sesi\u00f3n, rol, validaci\u00f3n)","etl/ (carga y calidad)","analisis/ (modelos)"]],
  ["Capa intermedia", "middleware", ["Flask, Werkzeug","pandas, statsmodels, scipy","pymssql","Tabler, Chart.js"]],
  ["Capa de software del sistema", "system software", ["SQL Server 2022","Docker, Caddy 2","Python 3.12","macOS / Linux"]]];
var C = [];
for (var i = 0; i < capas.length; i++){
  var y = 20 + i * 150; C.push(nuevo(d, capas[i][0], "Package", capas[i][1], 20, y, 1000, 120));
  for (var j = 0; j < capas[i][2].length; j++) nuevo(d, capas[i][2][j], "Package", "", 40 + j * 245, y + 45, 225, 60);
}
for (var i = 0; i < 3; i++) con(C[i], C[i+1], "Dependency", "", "use");
recto(d); save(d, "uml_paquetes");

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

// ============ 7. DIAGRAMAS DE MAQUINA DE ESTADOS ============
pkg("07 Estados");
function estado(d, n, acciones, l, t, w, h){ var e = el(n, "State"); for (var i in acciones) op(e, acciones[i][1], "", "Public", acciones[i][0]); put(d, e, l, t, w, h); return e; }
function ini(d, l, t){ var e = el(" ", "StateNode"); e.Subtype = 3; e.Update(); put(d, e, l, t, 20, 20); return e; }
function fin(d, l, t){ var e = el(" ", "StateNode"); e.Subtype = 4; e.Update(); put(d, e, l, t, 22, 22); return e; }
function tr(a, b, ev, gu, ac){ var t = a.Connectors.AddNew("", "StateFlow"); t.SupplierID = b.ElementID; if (ev) t.TransitionEvent = ev; if (gu) t.TransitionGuard = gu; if (ac) t.TransitionAction = ac; t.Update(); return t; }
// ST1 carga del ETL: en fila, OK arriba y ERROR abajo
d = dia("ST1 Carga del ETL", "Statechart");
var i0 = ini(d, 30, 160), s1 = estado(d, "En curso", [["entry","crear registro en etl_bitacora"],["do","ejecutar pasos del ETL"]], 160, 125, 230, 90);
var s2 = estado(d, "OK", [["entry","guardar filas cargadas"]], 560, 30, 220, 70), s3 = estado(d, "Error", [["entry","guardar el mensaje"]], 560, 250, 220, 70);
var f1 = fin(d, 900, 160);
tr(i0, s1, "carga solicitada"); tr(s1, s2, "fin", "sin error"); tr(s1, s3, "excepci\u00f3n"); tr(s2, f1); tr(s3, f1);
recto(d); save(d, "uml_est_carga");
// ST2 venta dentro del ETL: flujo de izquierda a derecha
d = dia("ST2 Venta dentro del ETL", "Statechart");
i0 = ini(d, 20, 175); var v1 = estado(d, "Le\u00edda", [], 110, 160, 150, 50);
var v2 = estado(d, "Rechazada", [["entry","guardar motivo"]], 400, 30, 190, 70);
var v3 = estado(d, "V\u00e1lida", [], 400, 160, 190, 50);
var v4 = estado(d, "Con advertencia", [["entry","guardar motivo"]], 400, 280, 190, 70);
var v5 = estado(d, "Cargada", [["entry","insertar en fact_ventas"]], 720, 160, 210, 60);
var fv1 = fin(d, 760, 55), fv2 = fin(d, 1010, 180);
tr(i0, v1); tr(v1, v2, "", "regla de rechazo"); tr(v1, v3, "", "sin problemas"); tr(v1, v4, "", "inconsistencia");
tr(v3, v5); tr(v4, v5); tr(v2, fv1); tr(v5, fv2);
recto(d); save(d, "uml_est_venta");
// ST3 sesion del usuario
d = dia("ST3 Sesi\u00f3n del usuario", "Statechart");
i0 = ini(d, 30, 75); var a0 = estado(d, "An\u00f3nimo", [], 120, 60, 170, 50);
var a2 = estado(d, "Autenticado", [["entry","crear sesi\u00f3n"],["exit","cerrar sesi\u00f3n"]], 520, 45, 220, 80);
var a3 = estado(d, "Bloqueado", [["do","responder 429 durante 5 min"]], 120, 300, 200, 70);
var f3 = fin(d, 840, 75);
tr(i0, a0);
tr(a0, a2, "login", "clave correcta");
tr(a2, f3, "logout o 8 h");
var t3 = tr(a0, a3, "", "5 fallos en 5 min");
var f4 = fin(d, 400, 324); tr(a3, f4, "pasan 5 min");
recto(d);
save(d, "uml_est_sesion");

// ============ 8. ACTIVIDAD (flujo principal, con carriles) ============
pkg("08 Actividad"); d = dia("AC1 De la venta a la decisi\u00f3n", "Activity");
var sd = d.SwimlaneDef; sd.Orientation = 0;
sd.Swimlanes.Add("Tienda (TPS)", 240); sd.Swimlanes.Add("ETL", 440); sd.Swimlanes.Add("Gerente general", 280); d.Update();
function nd(n, t, l, tp, w, h){ return nuevo(d, n, t, "", l, tp, w, h); }
var s0 = el(" ", "StateNode"); s0.Subtype = 100; s0.Update(); put(d, s0, 110, 50, 20, 20);
var x1 = nd("Registrar la venta", "Action", 30, 100, 180, 50);
var x2 = nd("Extraer ventas nuevas", "Action", 270, 100, 200, 50);
var x3 = nd("Clasificar cada venta", "Action", 270, 190, 200, 50);
var dd2 = nd("", "Decision", 355, 280, 30, 30);
var x7 = nd("Guardar rechazo con motivo", "Action", 500, 270, 160, 50);
var x8 = nd("Cargar al Data Warehouse", "Action", 270, 360, 200, 50);
var x9 = nd("Registrar la carga en la bit\u00e1cora", "Action", 270, 460, 200, 50);
var x10 = nd("Consultar KPIs y calidad", "Action", 720, 460, 200, 50);
var x11 = nd("Evaluar alternativas", "Action", 720, 550, 200, 50);
var x12 = nd("Aprobar y medir la decisi\u00f3n", "Action", 720, 640, 200, 50);
var ff = el(" ", "StateNode"); ff.Subtype = 101; ff.Update(); put(d, ff, 809, 730, 22, 22);
function cf(a, b, g){ var c = con(a, b, "ControlFlow"); if (g){ c.TransitionGuard = g; c.Update(); } return c; }
cf(s0, x1); cf(x1, x2, "cada noche"); cf(x2, x3); cf(x3, dd2); cf(dd2, x7, "inv\u00e1lida"); cf(dd2, x8, "v\u00e1lida"); var cr = cf(x7, x9); cf(x8, x9);
cf(x9, x10); cf(x10, x11); cf(x11, x12); cf(x12, ff);
recto(d); save(d, "uml_actividad_etl");

