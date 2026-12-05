var r = new ActiveXObject("EA.Repository"); r.OpenFile("C:\\elite\\elite.qea");
var root = r.Models.GetAt(0); root.Name = "Elite Retail UK - DSS"; root.Update();
function pkg(name){ var p = root.Packages.AddNew(name, ""); p.Update(); root.Packages.Refresh(); return p; }
function el(p, name, type, st){ var e = p.Elements.AddNew(name, type); if (st) e.Stereotype = st; e.Update(); p.Elements.Refresh(); return e; }
function dia(p, name, type){ var d = p.Diagrams.AddNew(name, type); d.Update(); p.Diagrams.Refresh(); return d; }
function put(d, e, l, t, w, h){ var o = d.DiagramObjects.AddNew("l="+l+";r="+(l+w)+";t="+(-t)+";b="+(-(t+h))+";", ""); o.ElementID = e.ElementID; o.Update(); return o; }
function con(a, b, type, name, st){ var c = a.Connectors.AddNew(name || "", type); c.SupplierID = b.ElementID; if (st) c.Stereotype = st; c.Update(); a.Connectors.Refresh(); return c; }
function save(d, f){ d.Update(); r.ReloadDiagram(d.DiagramID); r.GetProjectInterface().PutDiagramImageToFile(d.DiagramGUID, "C:\\elite\\" + f + ".png", 1); }

// 1. CASOS DE USO
var p = pkg("Casos de uso"); var d = dia(p, "Casos de uso", "Use Case");
var sys = el(p, "Sistema de soporte a decisiones", "Boundary"); put(d, sys, 230, 20, 520, 640);
var A = {}, U = {};
var actores = [["Vendedor",60,80],["Encargado de tienda",60,280],["Administrador",60,500],["Jefe de compras",880,80],["Gerente general",880,300],["Programador de tareas (ETL nocturno)",880,520]];
for (var i in actores){ var a = actores[i]; A[a[0]] = el(p, a[0], "Actor"); put(d, A[a[0]], a[1], a[2], 40, 70); }
var cus = [["CU02 Consultar desempe\u00f1o y meta",260,130],["CU03 Consultar clientes a contactar",260,200],["CU04 Registrar conteo de inventario",260,280],
  ["CU05 Registrar devoluci\u00f3n",260,350],["CU06 Analizar proveedores y categor\u00edas",510,130],["CU07 Consultar KPIs y calidad de datos",510,200],["CU08 Evaluar alternativas de decisi\u00f3n",510,280],
  ["CU09 Consultar modelos estad\u00edsticos",510,350],["CU10 Ejecutar carga ETL",390,470],["CU11 Revisar bit\u00e1cora y control de calidad",390,560]];
for (var i in cus){ var c = cus[i]; U[c[0].substr(0,4)] = el(p, c[0], "UseCase"); put(d, U[c[0].substr(0,4)], c[1], c[2], 210, 50); }
var rel = {"Vendedor":["CU02","CU03"],"Encargado de tienda":["CU02","CU04","CU05"],"Administrador":["CU10","CU11"],"Jefe de compras":["CU06","CU09"],"Gerente general":["CU07","CU08","CU09"],"Programador de tareas (ETL nocturno)":["CU10"]};
for (var a in rel) for (var j in rel[a]) con(A[a], U[rel[a][j]], "Association");
var val = el(p, "CU12 Validar permiso del rol", "UseCase"); put(d, val, 390, 50, 210, 50);
con(U["CU04"], val, "UseCase", "", "include"); con(U["CU05"], val, "UseCase", "", "include"); con(U["CU10"], val, "UseCase", "", "include");
save(d, "uml_casos_uso");

// 2. SECUENCIA: registrar conteo de inventario
p = pkg("Interacciones"); d = dia(p, "Registrar conteo de inventario", "Sequence");
var L = [["Encargado","Actor"],[":AppWeb","Sequence"],[":ServidorFlask","Sequence"],[":TPS SQL Server","Sequence"],[":ETL","Sequence"],[":DataWarehouse","Sequence"]], LL = [];
for (var i = 0; i < L.length; i++){ LL.push(el(p, L[i][0], L[i][1])); put(d, LL[i], 40 + i*170, 30, 100, 640); }
var msgs = [[0,1,"buscarProducto(texto)"],[1,2,"GET /api/producto?q=texto"],[2,3,"SELECT products_catalog"],[3,2,"productos"],[2,1,"lista JSON"],
  [0,1,"registrar(producto, stockSistema, stockContado)"],[1,2,"POST /api/conteo"],[2,2,"validarRol(encargado)"],[2,3,"INSERT inventario_conteos"],[2,1,"201 \u00abConteo registrado\u00bb"],
  [4,3,"leerConteosNuevos()"],[4,5,"cargar fact_inventario"],[4,5,"registrar etl_bitacora"]];
for (var i = 0; i < msgs.length; i++){ var m = msgs[i]; var c = con(LL[m[0]], LL[m[1]], "Sequence", m[2]); c.SequenceNo = i + 1; c.DiagramID = d.DiagramID; c.Update(); }
save(d, "uml_secuencia");

// 3. ACTIVIDAD: proceso ETL nocturno
p = pkg("Proceso ETL"); d = dia(p, "Carga nocturna ETL", "Activity");
function nodo(n, t, x, y, w, h, st){ var e = el(p, n, t, st); put(d, e, x, y, w, h); return e; }
var ini = el(p, "Inicio", "StateNode"); ini.Subtype = 100; ini.Update(); put(d, ini, 300, 20, 20, 20);
var a1 = nodo("Leer \u00faltimo txn_id de la bit\u00e1cora", "Action", 220, 70, 180, 45);
var a2 = nodo("Extraer ventas nuevas del TPS", "Action", 220, 140, 180, 45);
var a3 = nodo("Validar cada venta", "Action", 220, 210, 180, 45);
var d1 = nodo("\u00bfcantidad > 0 y referencias existen?", "Decision", 295, 280, 30, 30);
var a4 = nodo("Registrar RECHAZADA con motivo", "Action", 470, 275, 190, 45);
var d2 = nodo("\u00bfinconsistencia?", "Decision", 295, 350, 30, 30);
var a5 = nodo("Marcar ADVERTENCIA con motivo", "Action", 470, 345, 190, 45);
var mg = nodo("unir", "MergeNode", 295, 420, 30, 30);
var a6 = nodo("Cargar dimensiones (MERGE) y fact_ventas", "Action", 220, 480, 180, 45);
var a7 = nodo("Registrar carga en etl_bitacora (OK / ERROR)", "Action", 220, 550, 180, 50);
var fin = el(p, "Fin", "StateNode"); fin.Subtype = 101; fin.Update(); put(d, fin, 300, 630, 22, 22);
con(ini,a1,"ControlFlow"); con(a1,a2,"ControlFlow"); con(a2,a3,"ControlFlow"); con(a3,d1,"ControlFlow");
var g; g = con(d1,a4,"ControlFlow"); g.TransitionGuard = "no"; g.Update(); g = con(d1,d2,"ControlFlow"); g.TransitionGuard = "s\u00ed"; g.Update();
g = con(d2,a5,"ControlFlow"); g.TransitionGuard = "s\u00ed"; g.Update(); g = con(d2,mg,"ControlFlow"); g.TransitionGuard = "no"; g.Update();
con(a5,mg,"ControlFlow"); con(mg,a6,"ControlFlow"); con(a6,a7,"ControlFlow"); con(a7,fin,"ControlFlow"); con(a4,mg,"ControlFlow");
save(d, "uml_actividad_etl");

// 4. COMPONENTES
p = pkg("Componentes"); d = dia(p, "Componentes del sistema", "Component");
var nav = el(p, "Aplicaci\u00f3n web (HTML + Tabler + Chart.js)", "Component"); put(d, nav, 30, 40, 220, 80);
var api = el(p, "Servicio API (Flask)", "Component"); put(d, api, 330, 40, 200, 80);
var aut = el(p, "Autenticaci\u00f3n por rol", "Component"); put(d, aut, 330, 170, 200, 60);
var etl = el(p, "ETL (Python)", "Component"); put(d, etl, 620, 170, 180, 70);
var ana = el(p, "An\u00e1lisis estad\u00edstico (statsmodels, scipy)", "Component"); put(d, ana, 620, 40, 200, 80);
var tps = el(p, "TPS_Elite_Retail", "Component", "database"); put(d, tps, 330, 300, 200, 70);
var dw = el(p, "DW_Elite_Retail_Destino", "Component", "database"); put(d, dw, 620, 300, 200, 70);
var i1 = el(p, "API REST JSON", "Interface"); put(d, i1, 270, 60, 30, 30);
con(nav, i1, "Usage"); con(api, i1, "Realisation"); con(api, aut, "Usage"); con(api, tps, "Usage", "registros de tienda");
con(api, dw, "Usage", "consultas"); con(etl, tps, "Usage", "extrae"); con(etl, dw, "Usage", "carga"); con(ana, dw, "Usage", "lee"); con(api, ana, "Usage", "resultados.json");
save(d, "uml_componentes");

// 5. DESPLIEGUE
p = pkg("Despliegue"); d = dia(p, "Despliegue", "Deployment");
var pc = el(p, "PC del usuario", "Device"); put(d, pc, 30, 60, 200, 140);
var br = el(p, "Navegador web", "ExecutionEnvironment"); put(d, br, 45, 110, 170, 60);
var sv = el(p, "Servidor de la empresa (macOS / Linux)", "Node"); put(d, sv, 300, 30, 520, 420);
var py = el(p, "Python 3 (venv)", "ExecutionEnvironment"); put(d, py, 320, 80, 230, 200);
var af = el(p, "servidor.py", "Artifact"); put(d, af, 340, 120, 180, 40);
var ae = el(p, "etl_elite_retail.py", "Artifact"); put(d, ae, 340, 175, 180, 40);
var aa = el(p, "analisis.py", "Artifact"); put(d, aa, 340, 228, 180, 40);
var dk = el(p, "Docker: contenedor elite_mssql", "ExecutionEnvironment"); put(d, dk, 580, 80, 220, 200);
var sq = el(p, "SQL Server 2022", "ExecutionEnvironment"); put(d, sq, 595, 125, 190, 140);
var b1 = el(p, "TPS_Elite_Retail", "Artifact", "database"); put(d, b1, 605, 160, 170, 40);
var b2 = el(p, "DW_Elite_Retail_Destino", "Artifact", "database"); put(d, b2, 605, 210, 170, 40);
var cron = el(p, "Programador de tareas (cron, 02:00)", "ExecutionEnvironment"); put(d, cron, 320, 320, 230, 60);
var bk = el(p, "Almacenamiento de respaldos", "Device"); put(d, bk, 580, 320, 220, 60);
con(pc, sv, "Association", "HTTP :8800"); con(py, dk, "Association", "TDS :14333"); con(cron, ae, "Dependency", "ejecuta"); con(dk, bk, "Association", "respaldo diario");
save(d, "uml_despliegue");

// 6. CLASES: modelo estrella
p = pkg("Modelo de datos"); d = dia(p, "Modelo estrella (DW)", "Logical");
function tabla(n, attrs, x, y, h){ var e = el(p, n, "Class", "table"); for (var k in attrs){ var at = e.Attributes.AddNew(attrs[k][0], attrs[k][1]); at.Update(); } e.Attributes.Refresh(); put(d, e, x, y, 190, h); return e; }
var f = tabla("fact_ventas", [["sale_id","bigint"],["tiempo_key","int"],["tienda_key","int"],["producto_key","int"],["cliente_key","int"],["empleado_key","int"],["proveedor_key","int"],["metodo_pago_key","int"],["fecha_venta","date"],["quantity","int"],["unit_price","decimal"],["unit_cost","decimal"],["sales_amount","decimal"],["gross_margin","decimal"]], 330, 190, 250);
var dims = [["dim_tiempo",[["tiempo_key","int"],["a\u00f1o","int"],["mes","int"]],40,20],["dim_tienda",[["tienda_key","int"],["store_name","nvarchar"],["store_type","nvarchar"],["square_footage","decimal"]],330,20],
  ["dim_producto",[["producto_key","int"],["sku_code","nvarchar"],["category_name","nvarchar"],["unit_cost","decimal"]],620,20],["dim_cliente",[["cliente_key","int"],["customer_id","int"],["loyalty_tier_name","nvarchar"]],40,240],
  ["dim_proveedor",[["proveedor_key","int"],["company_name","nvarchar"],["country","nvarchar"]],620,240],["dim_empleado",[["empleado_key","int"],["staff_name","nvarchar"],["job_title","nvarchar"]],40,470],
  ["dim_metodo_pago",[["metodo_pago_key","int"],["payment_method_name","nvarchar"]],330,480]];
for (var k in dims){ var t = tabla(dims[k][0], dims[k][1], dims[k][2], dims[k][3], 30 + dims[k][1].length*16); var c = con(f, t, "Association"); c.ClientEnd.Cardinality = "0..*"; c.SupplierEnd.Cardinality = "1"; c.Update(); }
var fi = tabla("fact_inventario", [["conteo_id","int"],["stock_sistema","int"],["stock_contado","int"],["diferencia","int"]], 620, 470, 100);
var fd = tabla("fact_devoluciones", [["origen_id","bigint"],["quantity","int"],["motivo","nvarchar"]], 620, 600, 85);
save(d, "uml_clases_dw");

// 7. PAQUETES
p = pkg("Paquetes"); d = dia(p, "Paquetes del proyecto", "Package");
var P = {}; var ps = [["sql",40,40],["datos",260,40],["etl",480,40],["analisis",260,200],["app",480,200],["informe",700,200]];
for (var k in ps){ P[ps[k][0]] = el(p, ps[k][0], "Package"); put(d, P[ps[k][0]], ps[k][1], ps[k][2], 170, 90); }
con(P["etl"], P["datos"], "Dependency", "lee TPS"); con(P["etl"], P["sql"], "Dependency", "crea DW"); con(P["analisis"], P["etl"], "Dependency", "usa DW cargado");
con(P["app"], P["analisis"], "Dependency", "resultados"); con(P["informe"], P["analisis"], "Dependency", "gr\u00e1ficos");
save(d, "uml_paquetes");

r.CloseFile(); r.Exit(); WScript.Echo("ok");
