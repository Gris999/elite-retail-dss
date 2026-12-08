import SwiftUI
import Charts

// MARK: - Ayudas para leer el JSON
typealias J = [String: Any]
extension Dictionary where Key == String, Value == Any {
    func d(_ k: String) -> Double { (self[k] as? NSNumber)?.doubleValue ?? 0 }
    func s(_ k: String) -> String { self[k] as? String ?? (self[k] as? NSNumber)?.stringValue ?? "" }
    func o(_ k: String) -> J { self[k] as? J ?? [:] }
    func l(_ k: String) -> [J] { self[k] as? [J] ?? [] }
}

func libras(_ v: Double) -> String {
    let a = abs(v)
    if a >= 1e9 { return "£" + num(v / 1e6) + " M" }
    if a >= 1e6 { return String(format: "£%.1f M", v / 1e6).replacingOccurrences(of: ".", with: ",") }
    if a >= 1e3 { return String(format: "£%.0f mil", v / 1e3) }
    return String(format: "£%.0f", v)
}
func pct1(_ v: Double) -> String { String(format: "%.1f%%", v).replacingOccurrences(of: ".", with: ",") }
func num(_ v: Double) -> String {
    let n = Int(v.rounded()), d = String(abs(n))
    var r = ""; for (i, c) in d.reversed().enumerated() { if i > 0 && i % 3 == 0 { r.append(".") }; r.append(c) }
    return (n < 0 ? "−" : "") + String(r.reversed())
}
/// Abre UMA desde cualquier pestaña (botón en la barra superior: nunca tapa los datos).
private struct AbrirUMAKey: EnvironmentKey { static let defaultValue: () -> Void = {} }
extension EnvironmentValues { var abrirUMA: () -> Void { get { self[AbrirUMAKey.self] } set { self[AbrirUMAKey.self] = newValue } } }
private let meses = ["", "Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
func mesCorto(_ tk: Double) -> String { meses[Int(tk) % 100] }
func fechaCorta(_ iso: String) -> String {
    let p = iso.prefix(10).split(separator: "-"); guard p.count == 3, let m = Int(p[1]), (1...12).contains(m) else { return iso }
    return "\(Int(p[2]) ?? 0) \(meses[m].lowercased()) \(p[0])"
}
func corto(_ t: String) -> String { t.replacingOccurrences(of: "Elite Retail - ", with: "") }

// MARK: - Piezas
struct Kpi: View {
    let titulo: String, valor: String
    var nota: String = ""
    var color: Color = .primary
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(titulo).font(.footnote.weight(.medium)).foregroundStyle(.secondary).lineLimit(1)
            Text(valor).font(.title2.weight(.bold)).foregroundStyle(color).minimumScaleFactor(0.6).lineLimit(1)
            if !nota.isEmpty && nota.count <= 14 { Text(nota).font(.caption.weight(.medium)).foregroundStyle(color == .primary ? .secondary : color) }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).padding(16)
        .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))
    }
}

struct Tarjeta<C: View>: View {
    let titulo: String
    @ViewBuilder var contenido: C
    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text(titulo).font(.title3.weight(.semibold))
            contenido
        }
        .frame(maxWidth: .infinity, alignment: .leading).padding(18)
        .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))
    }
}

struct Fila: View {
    let izq: String, der: String
    var sub: String = ""
    var body: some View {
        HStack(alignment: .top) {
            VStack(alignment: .leading, spacing: 1) {
                Text(izq).lineLimit(2).fixedSize(horizontal: false, vertical: true)
            }.layoutPriority(1)
            Spacer()
            Text(der).fontWeight(.semibold).monospacedDigit().foregroundStyle(naranja).lineLimit(1).fixedSize()
        }
    }
}

struct Barras: View {
    let datos: [(String, Double)]
    var body: some View {
        let mx = datos.map(\.1).max() ?? 1, mn = datos.map(\.1).min() ?? 0
        VStack(spacing: 14) {
            if datos.count > 1, mx > 0, (mx - mn) / mx < 0.05 {
                Label("Casi iguales: la diferencia es de solo \(pct1(100 * (mx - mn) / mx))", systemImage: "equal.circle")
                    .font(.footnote).foregroundStyle(.secondary).frame(maxWidth: .infinity, alignment: .leading)
            }
            ForEach(Array(datos.enumerated()), id: \.offset) { i, x in
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Text("\(i + 1)").font(.footnote.weight(.bold)).foregroundStyle(.secondary).frame(width: 18, alignment: .leading)
                        Text(x.0).lineLimit(1)
                        Spacer()
                        Text(libras(x.1)).fontWeight(.semibold).monospacedDigit()
                    }
                    GeometryReader { g in
                        Capsule().fill(Color(.systemGray5)).overlay(alignment: .leading) {
                            Capsule().fill(naranja.gradient).frame(width: g.size.width * x.1 / mx)
                        }
                    }
                    .frame(height: 6)
                }
            }
        }
    }
}

// MARK: - Pantalla principal: pestañas según el rol (igual que la web)
struct Pestana: Identifiable { let id: String; let titulo: String; let icono: String; let ruta: String }

let PESTANAS: [String: [Pestana]] = [
    "gerente": [.init(id: "resumen", titulo: "Resumen", icono: "chart.bar.xaxis", ruta: "gerente"),
                .init(id: "clientes", titulo: "Clientes", icono: "person.2", ruta: "gerente"),
                .init(id: "decisiones", titulo: "Decisiones", icono: "checklist", ruta: "gerente"),
                .init(id: "analisis", titulo: "Análisis", icono: "function", ruta: "gerente"),
                .init(id: "calidad", titulo: "Calidad", icono: "checkmark.shield", ruta: "gerente")],
    "compras": [.init(id: "compras", titulo: "Proveedores", icono: "shippingbox", ruta: "compras"),
                .init(id: "precios", titulo: "Precios", icono: "tag", ruta: "compras")],
    "admin": [.init(id: "admin", titulo: "Sistema", icono: "server.rack", ruta: "admin")],
]

struct Tablero: View {
    @EnvironmentObject var sesion: Sesion
    @State private var uma = false
    @AppStorage("avatar3") private var avatar = EstiloAvatar.tresD.rawValue
    private var pestanas: [Pestana] { PESTANAS[sesion.yo?.rol ?? ""] ?? PESTANAS["admin"]! }

    var body: some View {
        Group {
            if pestanas.count == 1 { Pantalla(p: pestanas[0]) }
            else {
                TabView {
                    ForEach(pestanas) { p in Pantalla(p: p).tabItem { Label(p.titulo, systemImage: p.icono) } }
                }
            }
        }
        .environment(\.abrirUMA, { uma = true })
        .overlay(alignment: .bottomTrailing) {
            // UMA flotando abajo a la derecha, encima de la barra de pestañas
            Button { uma = true } label: {
                Avatar(estilo: EstiloAvatar(rawValue: avatar) ?? .tresD, estado: .lista)
                    .frame(width: 74, height: 74).allowsHitTesting(false)
                    .contentShape(Circle())
            }
            .buttonStyle(.plain)
            .padding(.trailing, 12)
            .padding(.bottom, pestanas.count == 1 ? 12 : 64)
            .accessibilityLabel("Hablar con UMA, la asistente")
        }
        .sheet(isPresented: $uma) { Chat() }
    }
}

/// Una pestaña: carga su JSON y dibuja la vista que le toca.
struct Pantalla: View {
    let p: Pestana
    @Environment(\.abrirUMA) private var abrirUMA
    @EnvironmentObject var sesion: Sesion
    @State private var datos: J = [:]
    @State private var error = ""
    @State private var ajustes = false
    @State private var archivo: URL?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 14) {
                    if !error.isEmpty { Text(error).foregroundStyle(.red).font(.footnote) }
                    if datos.isEmpty && error.isEmpty { ProgressView().padding(60) }
                    else {
                        switch p.id {
                        case "resumen": Gerente(d: datos)
                        case "clientes": GerenteClientes(r: datos.o("r"))
                        case "decisiones": GerenteDecisiones(r: datos.o("r"))
                        case "analisis": GerenteAnalisis(r: datos.o("r"))
                        case "calidad": GerenteCalidad(r: datos.o("r"))
                        case "compras": Compras(d: datos)
                        case "precios": Precios(d: datos)
                        default: Admin(d: datos)
                        }
                    }
                    if !actualizado.isEmpty {
                        Label("Datos actualizados: \(actualizado)", systemImage: "clock").font(.caption).foregroundStyle(.secondary)
                    }
                    if let f = archivo {
                        ShareLink(item: f) {
                            Label("Exportar a Excel", systemImage: "tablecells").fontWeight(.semibold).frame(maxWidth: .infinity).padding(.vertical, 6)
                        }
                        .buttonStyle(.bordered).tint(naranja).padding(.top, 6)
                    }
                }
                .padding(16).padding(.bottom, 110)
            }
            .background(Color(.systemGroupedBackground))
            .refreshable { await cargar() }
            .navigationTitle(p.titulo)
            .toolbarTitleDisplayMode(.inlineLarge)
            .toolbar {
                if let f = archivo {
                    ShareLink(item: f) { Image(systemName: "square.and.arrow.up") }.accessibilityLabel("Exportar a Excel")
                }
                Button { ajustes = true } label: { Image(systemName: "person.crop.circle") }.accessibilityLabel("Cuenta y ajustes")
            }
            .sheet(isPresented: $ajustes) { Ajustes() }
            .task { if datos.isEmpty { await cargar() } }
        }
    }

    @State private var actualizado = ""
    private func cargar() async {
        #if DEBUG
        if let f = ProcessInfo.processInfo.environment["DEMO_JSON"], let d = try? Data(contentsOf: URL(fileURLWithPath: f)),
           let j = try? JSONSerialization.jsonObject(with: d) as? J { datos = j; archivo = exportar(j, p.titulo); return }
        #endif
        do { datos = try await Api.shared.json("api/\(p.ruta)"); error = ""; archivo = exportar(datos, p.titulo)
             actualizado = ((try? await Api.shared.json("api/yo"))?["actualizado"] as? String) ?? "" }
        catch ErrorApi.sinSesion { await sesion.salir() }
        catch { self.error = "No pude cargar los datos: \(error.localizedDescription)" }
    }
}

// MARK: - Tarjeta héroe naranja (el número principal de cada pantalla)
struct Heroe: View {
    let titulo: String, valor: String
    var etiqueta: String = ""
    var serie: [Double] = []
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(titulo).font(.subheadline.weight(.medium)).foregroundStyle(.white.opacity(0.85))
            Text(valor).font(.system(size: 38, weight: .bold, design: .rounded)).foregroundStyle(.white).minimumScaleFactor(0.6).lineLimit(1)
            if !etiqueta.isEmpty {
                Text(etiqueta).font(.footnote.weight(.semibold)).padding(.horizontal, 10).padding(.vertical, 4)
                    .background(.white.opacity(0.2), in: Capsule()).foregroundStyle(.white)
            }
            if serie.count > 1 {
                let lo = (serie.min() ?? 0) * 0.97, hi = (serie.max() ?? 1) * 1.01
                Chart(Array(serie.enumerated()), id: \.offset) { i, v in
                    AreaMark(x: .value("i", i), yStart: .value("b", lo), yEnd: .value("v", v)).foregroundStyle(.white.opacity(0.22)).interpolationMethod(.catmullRom)
                    LineMark(x: .value("i", i), y: .value("v", v)).foregroundStyle(.white).lineStyle(StrokeStyle(lineWidth: 2.5)).interpolationMethod(.catmullRom)
                }
                .chartXAxis(.hidden).chartYAxis(.hidden).chartXScale(domain: 0...(serie.count - 1)).chartYScale(domain: lo...max(hi, lo + 1))
                .frame(height: 80).padding(.top, 8)
            }
        }
        .padding(20).frame(maxWidth: .infinity, alignment: .leading)
        .background(LinearGradient(colors: [naranja, Color(red: 0.60, green: 0.20, blue: 0.07)], startPoint: .topLeading, endPoint: .bottomTrailing), in: RoundedRectangle(cornerRadius: 26))
    }
}

// MARK: - Gerente
struct Gerente: View {
    let d: J
    var body: some View {
        let r = d.o("r"), k = r.o("kpis"), mes = d.l("mes")
        let meta = mes.reduce(0) { $0 + $1.d("meta") }, pct = meta > 0 ? mes.reduce(0) { $0 + $1.d("ventas") } / meta * 100 : 0
        VStack(alignment: .leading, spacing: 6) {
            Text("Ventas 2025").font(.subheadline.weight(.medium)).foregroundStyle(.white.opacity(0.8))
            Text(libras(k.d("ventas"))).font(.system(size: 40, weight: .bold, design: .rounded)).foregroundStyle(.white)
            Text(String(format: "%.0f%% de la meta", pct)).font(.footnote.weight(.semibold))
                .padding(.horizontal, 10).padding(.vertical, 4).background(.white.opacity(0.2), in: Capsule()).foregroundStyle(.white)
            Chart(Array(mes.enumerated()), id: \.offset) { i, m in
                AreaMark(x: .value("Mes", i), yStart: .value("b", (mes.map { $0.d("ventas") }.min() ?? 0) * 0.97), yEnd: .value("V", m.d("ventas"))).foregroundStyle(.white.opacity(0.22)).interpolationMethod(.catmullRom)
                LineMark(x: .value("Mes", i), y: .value("V", m.d("ventas"))).foregroundStyle(.white).lineStyle(StrokeStyle(lineWidth: 2.5)).interpolationMethod(.catmullRom)
            }
            .chartXAxis(.hidden).chartYAxis(.hidden).chartXScale(domain: 0...max(1, mes.count - 1))
            .chartYScale(domain: (mes.map { $0.d("ventas") }.min() ?? 0) * 0.97 ... (mes.map { $0.d("ventas") }.max() ?? 1) * 1.01)
            .frame(height: 90).padding(.top, 8)
        }
        .padding(20).frame(maxWidth: .infinity, alignment: .leading)
        .background(LinearGradient(colors: [naranja, Color(red: 0.60, green: 0.20, blue: 0.07)], startPoint: .topLeading, endPoint: .bottomTrailing), in: RoundedRectangle(cornerRadius: 26))
        HStack(spacing: 12) {
            Kpi(titulo: "Margen", valor: String(format: "%.0f%%", k.d("margen_pct")))
            Kpi(titulo: "Ticket", valor: libras(k.d("ticket_promedio")))
            Kpi(titulo: "Clientes", valor: String(format: "%.0f mil", k.d("clientes") / 1000))
        }
        .fixedSize(horizontal: false, vertical: true)
        Tarjeta(titulo: "Top tiendas") { Barras(datos: d.l("mercados").prefix(5).map { (corto($0.s("mercado")), $0.d("ventas")) }) }
        Tarjeta(titulo: "Cómo pagan") {
            Chart(Array(r.l("pago").enumerated()), id: \.offset) { _, p in
                SectorMark(angle: .value("v", p.d("ventas")), innerRadius: .ratio(0.62), angularInset: 3).cornerRadius(4)
                    .foregroundStyle(by: .value("Método", p.s("metodo")))
            }
            .chartForegroundStyleScale(range: [naranja, naranjaClaro, .brown, .gray, .orange.opacity(0.5)])
            .chartLegend(position: .trailing, alignment: .center)
            .frame(height: 150)
        }
    }
}

// MARK: - Compras
struct Compras: View {
    let d: J
    var body: some View {
        let esc = d.o("escenario"), pr = d.o("proveedores_resumen")
        Heroe(titulo: "Si el costo sube 10%", valor: libras(-esc.d("perdida")), etiqueta: "de margen perdido")
        HStack(spacing: 12) {
            Kpi(titulo: "Proveedores", valor: num(pr.d("n")))
            Kpi(titulo: "Peso top 3", valor: String(format: "%.0f%%", pr.d("top3_pct")))
        }
        .fixedSize(horizontal: false, vertical: true)
        Tarjeta(titulo: "Ventas por categoría") { Barras(datos: d.l("categorias").prefix(5).map { ($0.s("categoria"), $0.d("ventas")) }) }
        Tarjeta(titulo: "Productos que suben") {
            ForEach(Array(d.l("tendencia").prefix(5).enumerated()), id: \.offset) { _, p in
                let c = p.d("prev_90") > 0 ? (p.d("ult_90") / p.d("prev_90") - 1) * 100 : 0
                Fila(izq: p.s("product_name"), der: String(format: "%+.0f%%", c))
            }
        }
    }
}
// MARK: - Admin
struct Admin: View {
    let d: J
    var body: some View {
        let b = d.l("bitacora"), u = b.first ?? [:], p = d.o("pendientes")
        Heroe(titulo: "Última carga", valor: u.s("estado").isEmpty ? "—" : u.s("estado"), etiqueta: String(u.s("inicio").prefix(16)))
        HStack(spacing: 12) {
            Kpi(titulo: "Pendientes", valor: num(p.d("conteos") + p.d("devoluciones")))
            Kpi(titulo: "Usuarios", valor: num(Double(d.l("usuarios").count)))
        }
        .fixedSize(horizontal: false, vertical: true)
        Tarjeta(titulo: "Cargas recientes") {
            ForEach(Array(b.prefix(5).enumerated()), id: \.offset) { _, c in
                Fila(izq: String(c.s("inicio").prefix(16)), der: c.s("estado"))
            }
        }
    }
}
// MARK: - Gerente · Clientes
struct GerenteClientes: View {
    let r: J
    var body: some View {
        let f = r.o("fin_mkt")
        Heroe(titulo: "Clientes que vuelven", valor: pct1(f.d("retencion_pct")), etiqueta: "compraron más de una vez")
        HStack(spacing: 12) {
            Kpi(titulo: "Valor cliente", valor: libras(f.d("clv")))
            Kpi(titulo: "Gasto anual", valor: libras(f.d("gasto_anual_cliente")))
        }
        .fixedSize(horizontal: false, vertical: true)
        Tarjeta(titulo: "Grupos") {
            Chart(Array(r.l("segmentos").enumerated()), id: \.offset) { _, s in
                SectorMark(angle: .value("v", s.d("ventas")), innerRadius: .ratio(0.62), angularInset: 3).cornerRadius(4)
                    .foregroundStyle(by: .value("Grupo", s.s("segmento")))
            }
            .chartForegroundStyleScale(range: [naranja, naranjaClaro, .brown, .gray, .orange.opacity(0.5), .secondary])
            .frame(height: 220)
        }
        Tarjeta(titulo: "Gasto por nivel") { Barras(datos: r.l("fidelidad").map { ($0.s("nivel"), $0.d("ventas_por_cliente")) }) }
    }
}
// MARK: - Gerente · Decisiones (elige → registra → mide)
struct GerenteDecisiones: View {
    let r: J
    @State private var dec: J = [:]
    @State private var elegida: J?
    @State private var fallo = ""
    @State private var cambio: (Int, String, String)?
    @State private var motivo = ""
    var body: some View {
        let lista = dec.l("decisiones"), abiertas = lista.filter { ["Aprobada", "En curso"].contains($0.s("estado")) }
        let ya = Set(lista.filter { $0.s("estado") != "Descartada" }.map { $0.s("alternativa") })
        let alt = r.o("alternativas").l("tabla").sorted { $0.d("puntaje") > $1.d("puntaje") }
        if !fallo.isEmpty { Text(fallo).font(.footnote).foregroundStyle(.red).onTapGesture { fallo = "" } }
        Heroe(titulo: "Decisiones en marcha", valor: "\(abiertas.count)", etiqueta: { let n = abiertas.filter { $0["vencida"] as? Bool == true }.count; return n == 1 ? "1 vencida" : "\(n) vencidas" }())
        Tarjeta(titulo: "Seguimiento") {
            if abiertas.isEmpty { Text("Aprueba una opción de abajo").foregroundStyle(.secondary) }
            ForEach(Array(abiertas.prefix(6).enumerated()), id: \.offset) { _, x in
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Text(x.s("alternativa")).fontWeight(.semibold).lineLimit(2)
                        Spacer()
                        Menu(x.s("estado")) {
                            ForEach((x["siguientes"] as? [String]) ?? [], id: \.self) { e in
                                Button(e == "En curso" ? "Iniciar" : e == "Hecha" ? "Terminar" : "Descartar…", role: e == "Descartada" ? .destructive : nil) {
                                    cambio = (Int(x.d("decision_id")), e, x.s("estado")); motivo = ""
                                }
                            }
                        }
                        .font(.footnote.weight(.semibold))
                    }
                    ProgressView(value: x.d("avance_pct"), total: 100).tint(x["vencida"] as? Bool == true ? .red : naranja)
                    Text("\(Int(x.d("avance_real")))% de avance · hasta \(fechaCorta(x.s("fecha_limite")))\(x["vencida"] as? Bool == true ? " · vencida" : "")")
                        .font(.caption.weight(.medium)).foregroundStyle(x["vencida"] as? Bool == true ? .red : .secondary)
                    Text("\(x.s("kpi_nombre")) · \(x.s("responsable"))").font(.caption).foregroundStyle(.secondary)
                }
                .padding(.vertical, 4)
            }
        }
        Tarjeta(titulo: "Opciones") {
            let pendientes = alt.filter { !ya.contains($0.s("alternativa")) }
            if pendientes.isEmpty { Text("Ya decidiste todas las opciones").foregroundStyle(.secondary) }
            ForEach(Array(pendientes.prefix(5).enumerated()), id: \.offset) { i, a in
                HStack {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(a.s("alternativa")).lineLimit(2)
                        Text("Prioridad \(String(format: "%.1f", a.d("puntaje")).replacingOccurrences(of: ".", with: ",")) de 5").font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button("Aprobar") { elegida = a }.buttonStyle(.borderedProminent).frame(minWidth: 88, minHeight: 44)
                }
            }
        }
        .task { await cargar() }
        .alert(cambio?.1 == "Descartada" ? "¿Descartar esta decisión?" : cambio?.1 == "Hecha" ? "¿Marcar como terminada?" : "¿Iniciar el seguimiento?",
               isPresented: Binding(get: { cambio != nil }, set: { if !$0 { cambio = nil } })) {
            if cambio?.1 == "Descartada" { TextField("Motivo (obligatorio)", text: $motivo) }
            Button("Cancelar", role: .cancel) { cambio = nil }
            Button("Confirmar") { if let c = cambio { Task { await cambiar(c) } } }
                .disabled(cambio?.1 == "Descartada" && motivo.trimmingCharacters(in: .whitespaces).count < 3)
        } message: { Text(cambio?.1 == "Descartada" ? "Escribe por qué. Queda en el historial." : "Queda registrado en el historial.") }
        .sheet(item: Binding(get: { elegida.map { Elegida(a: $0) } }, set: { if $0 == nil { elegida = nil } })) { e in
            NuevaDecision(alternativa: e.a.s("alternativa"), kpis: dec.l("kpis")) { await cargar() }
        }
    }
    private func cargar() async { dec = (try? await Api.shared.json("api/decisiones")) ?? dec }
    private func cambiar(_ c: (Int, String, String)) async {
        let com = c.1 == "Descartada" ? motivo : "Desde iPhone"
        do { _ = try await Api.shared.enviar("api/decisiones/\(c.0)/estado", ["estado": c.1, "comentario": com]); fallo = "" }
        catch { fallo = "No se cambió. Sigue en «\(c.2)». " + error.localizedDescription }
        cambio = nil; await cargar()
    }
}

struct Elegida: Identifiable { let a: J; var id: String { a.s("alternativa") } }

struct NuevaDecision: View {
    let alternativa: String
    let kpis: [J]
    var listo: () async -> Void
    @Environment(\.dismiss) private var cerrar
    @State private var responsable = ""
    @State private var limite = Calendar.current.date(byAdding: .month, value: 3, to: .now) ?? .now
    @State private var kpi = "ventas_mes"
    @State private var meta = ""
    @State private var error = ""
    var body: some View {
        NavigationStack {
            Form {
                Section { Text(alternativa).fontWeight(.semibold) }
                Section("¿Quién y para cuándo?") {
                    TextField("Responsable", text: $responsable)
                    DatePicker("Fecha límite", selection: $limite, displayedComponents: .date)
                }
                Section("¿Cómo sabremos si funcionó?") {
                    Picker("Indicador", selection: $kpi) { ForEach(Array(kpis.enumerated()), id: \.offset) { _, k in Text(k.s("nombre")).tag(k.s("id")) } }
                        .onChange(of: kpi) { sugerir() }
                    TextField("Meta", text: $meta).keyboardType(.decimalPad)
                }
                if !error.isEmpty { Text(error).foregroundStyle(.red) }
            }
            .navigationTitle("Aprobar").navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Cancelar") { cerrar() } }
                ToolbarItem(placement: .confirmationAction) { Button("Guardar") { Task { await guardar() } }.disabled(responsable.isEmpty || meta.isEmpty) }
            }
            .onAppear { sugerir() }
        }
    }
    private func sugerir() {
        let a = kpis.first { $0.s("id") == kpi }?.d("actual") ?? 0
        meta = kpi == "clientes_riesgo" ? String(Int(a * 0.8)) : kpi == "margen_pct" ? String(format: "%.1f", a + 1) : String(Int(a * 1.05))
    }
    private func guardar() async {
        let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd"
        do {
            _ = try await Api.shared.enviar("api/decisiones", ["alternativa": alternativa, "responsable": responsable, "fecha_limite": f.string(from: limite),
                                                              "kpi": kpi, "meta": meta.replacingOccurrences(of: ",", with: ".")])
            await listo(); cerrar()
        } catch { self.error = error.localizedDescription }
    }
}
// MARK: - Gerente · Análisis
struct GerenteAnalisis: View {
    let r: J
    var body: some View {
        let t = r.o("regresion_tiendas"), p = r.o("regresion_precio"), e = r.o("empleados")
        Heroe(titulo: "Lo que mueve las ventas", valor: "El mes", etiqueta: String(format: "explica el %.0f%% de las subidas y bajadas", t.d("r2") * 100))
        Tarjeta(titulo: "¿Qué influye?") {
            Fila(izq: "Tamaño de tienda", der: t.d("p_m2") < 0.05 ? "Sí" : "No")
            Fila(izq: "Precio", der: p.d("p") < 0.05 ? "Sí" : "No")
            Fila(izq: "Vendedor", der: e.d("cv_pct") > 10 ? "Sí" : "Poco")
        }
        Tarjeta(titulo: "Productos") {
            Fila(izq: "Hacen el 80% de ventas", der: String(format: "%.0f%%", r.o("pareto_productos").d("pct_productos_80_ventas")))
            Fila(izq: "Inactivos vendidos", der: num(r.o("inactivos").d("productos")))
        }
    }
}
// MARK: - Gerente · Calidad de datos
struct GerenteCalidad: View {
    let r: J
    var body: some View {
        let c = r.o("calidad")
        Heroe(titulo: "Ventas con alguna alerta", valor: pct1(c.d("ventas_con_algun_problema_pct")), etiqueta: "Se cargan igual: solo se marcan")
        Tarjeta(titulo: "Problemas encontrados") {
            ForEach(Array(c.l("problemas").filter { $0["pct"] != nil && !($0["pct"] is NSNull) }.prefix(5).enumerated()), id: \.offset) { _, x in
                Fila(izq: x.s("motivo").replacingOccurrences(of: "Gerente (manager_id) no existe en staff_records", with: "Tienda con gerente que no figura en la lista de empleados"), der: pct1(x.d("pct"))) }
        }
    }
}
// MARK: - Compras · Precios
struct Precios: View {
    let d: J
    var body: some View {
        let o = d.o("optimizacion")
        Heroe(titulo: "Ganancia con el reparto sugerido", valor: libras(o.d("margen_neto_optimo") - o.d("margen_neto_uniforme")), etiqueta: "presupuesto \(libras(o.d("presupuesto")))")
        Tarjeta(titulo: "Presupuesto por categoría") { Barras(datos: o.l("reparto").prefix(6).map { ($0.s("categoria"), $0.d("presupuesto")) }) }
        Tarjeta(titulo: "¿El precio influye?") { Fila(izq: "En lo que se vende", der: d.o("regresion_precio").d("p") < 0.05 ? "Sí" : "No") }
    }
}
// MARK: - Exportar a Excel (CSV que Excel abre directo, con todas las tablas de la pestaña)
func exportar(_ d: J, _ nombre: String) -> URL? {
    var tablas: [(String, [J])] = []
    func juntar(_ x: J, _ pre: String) {
        for k in x.keys.sorted() {
            if let l = x[k] as? [J], !l.isEmpty { tablas.append((pre + k, l)) }
            else if let o = x[k] as? J {
                if let t = o["tabla"] as? [J] ?? o["reparto"] as? [J] ?? o["problemas"] as? [J] ?? o["top"] as? [J] { tablas.append((pre + k, t)) }
                if pre.isEmpty && k == "r" { juntar(o, "") }
            }
        }
    }
    juntar(d, "")
    guard !tablas.isEmpty else { return nil }
    func celda(_ v: Any?) -> String {
        var t: String
        if let n = v as? NSNumber { t = n.stringValue.replacingOccurrences(of: ".", with: ",") } else { t = v.map { "\($0)" } ?? "" }
        if t.contains(";") || t.contains("\"") || t.contains("\n") { t = "\"" + t.replacingOccurrences(of: "\"", with: "\"\"") + "\"" }
        return t
    }
    var csv = "\u{FEFF}"
    for (n, filas) in tablas {
        let cols = filas.flatMap { $0.keys }.reduce(into: [String]()) { if !$0.contains($1) { $0.append($1) } }
        csv += n.replacingOccurrences(of: "_", with: " ").uppercased() + "\n" + cols.joined(separator: ";") + "\n"
        for f in filas { csv += cols.map { celda(f[$0]) }.joined(separator: ";") + "\n" }
        csv += "\n"
    }
    let url = FileManager.default.temporaryDirectory.appendingPathComponent("Elite Retail - \(nombre).csv")
    try? csv.data(using: .utf8)?.write(to: url)
    return url
}
