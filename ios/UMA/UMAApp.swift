import SwiftUI

@main
struct UMAApp: App {
    @StateObject private var sesion = Sesion()
    var body: some Scene {
        WindowGroup {
            Group {
                if sesion.cargando { ProgressView() }
                else if sesion.yo == nil { Entrar() }
                else {
                    Tablero()
                }
            }
            .environmentObject(sesion)
            .tint(naranja)
            .fontDesign(.rounded)
            .task { await sesion.recuperar() }
        }
    }
}

@MainActor
final class Sesion: ObservableObject {
    @Published var yo: Yo?
    @Published var cargando = true
    func recuperar() async {
        #if DEBUG
        if ProcessInfo.processInfo.environment["DEMO_JSON"] != nil {
            yo = try? JSONDecoder().decode(Yo.self, from: Data(#"{"usuario":"demo","rol":"gerente","nombre":"Demo"}"#.utf8)); cargando = false; return
        }
        #endif
        await Api.shared.buscarServidor()
        yo = try? await Api.shared.yo()
        cargando = false
    }
    func salir() async {
        await Api.shared.salir()
        yo = nil
    }
}

struct Mensaje: Identifiable, Equatable {
    let id = UUID()
    let deMi: Bool
    let texto: String
    var meta: String = ""
}

// MARK: - Iniciar sesión
struct Entrar: View {
    @EnvironmentObject var sesion: Sesion
    @AppStorage("servidor") private var servidor = Api.servidorPorDefecto
    @AppStorage("avatar3") private var avatar = EstiloAvatar.tresD.rawValue
    @State private var usuario = ""
    @State private var clave = ""
    @State private var error = ""
    @State private var enviando = false

    var body: some View {
        ScrollView {
            VStack(spacing: 18) {
                Avatar(estilo: EstiloAvatar(rawValue: avatar) ?? .tresD, estado: .lista).frame(width: 150).padding(.top, 40)
                Text("Elite Retail").font(.largeTitle.bold())
                Text("Tus números en el bolsillo").foregroundStyle(.secondary)
                VStack(spacing: 12) {
                    TextField("Usuario", text: $usuario).textContentType(.username).textInputAutocapitalization(.never).autocorrectionDisabled()
                    SecureField("Contraseña", text: $clave).textContentType(.password)
                    TextField("Servidor", text: $servidor).textInputAutocapitalization(.never).autocorrectionDisabled().keyboardType(.URL).font(.footnote)
                }
                .textFieldStyle(.roundedBorder)
                if !error.isEmpty { Text(error).foregroundStyle(.red).font(.footnote) }
                Button {
                    Task {
                        enviando = true; error = ""
                        do { sesion.yo = try await Api.shared.entrar(usuario, clave) } catch { self.error = error.localizedDescription }
                        enviando = false
                    }
                } label: { Text(enviando ? "Entrando…" : "Entrar").frame(maxWidth: .infinity).padding(.vertical, 6) }
                .buttonStyle(.borderedProminent).disabled(usuario.isEmpty || clave.isEmpty || enviando)
                Text("Usa el mismo usuario de la web. El iPhone debe estar en la misma Wi-Fi que la Mac.").font(.caption).foregroundStyle(.secondary).multilineTextAlignment(.center)
            }
            .padding(24)
        }
    }
}

// MARK: - Conversación
struct Chat: View {
    @EnvironmentObject var sesion: Sesion
    @StateObject private var voz = Voz()
    @AppStorage("avatar3") private var avatar = EstiloAvatar.tresD.rawValue
    @AppStorage("hablar") private var hablar = true
    @State private var mensajes: [Mensaje] = []
    @State private var texto = ""
    @State private var pensando = false
    @State private var ajustes = false

    private var estado: EstadoUMA { voz.escuchando ? .escucha : pensando ? .piensa : voz.hablando ? .habla : .lista }
    private var rotulo: String { ["Te escucho…", "Pensando…", "Hablando…", "Toca el micrófono o escribe"][[EstadoUMA.escucha, .piensa, .habla, .lista].firstIndex(of: estado)!] }
    private let sugerencias = ["¿Cómo vamos frente a la meta?", "¿Qué clientes se están yendo?", "¿Cuánto venderemos en enero?", "¿Qué tienda vendió peor?"]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                VStack(spacing: 6) {
                    Avatar(estilo: EstiloAvatar(rawValue: avatar) ?? .tresD, estado: estado).frame(width: mensajes.isEmpty ? 190 : 110)
                        .animation(.spring(duration: 0.35), value: mensajes.isEmpty)
                    Text(voz.escuchando && !voz.parcial.isEmpty ? voz.parcial : rotulo).font(.subheadline).foregroundStyle(.secondary).lineLimit(2).padding(.horizontal)
                }
                .padding(.vertical, 10)

                ScrollViewReader { sv in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 10) {
                            if mensajes.isEmpty {
                                Text("Hola \(sesion.yo?.nombre.components(separatedBy: " ").first ?? ""), ¿qué quieres saber?").font(.title3.weight(.semibold)).padding(.bottom, 4)
                                ForEach(sugerencias, id: \.self) { s in
                                    Button(s) { enviar(s) }.buttonStyle(.bordered).buttonBorderShape(.capsule)
                                }
                            }
                            ForEach(mensajes) { m in Burbuja(m: m).id(m.id) }
                        }
                        .padding()
                    }
                    .onChange(of: mensajes) { if let u = mensajes.last { withAnimation { sv.scrollTo(u.id, anchor: .bottom) } } }
                }

                HStack(spacing: 10) {
                    TextField("Pregúntale algo a UMA", text: $texto, axis: .vertical).textFieldStyle(.roundedBorder).lineLimit(1...4).onSubmit { enviar(texto) }
                    if texto.isEmpty {
                        Button { microfono() } label: {
                            Image(systemName: voz.escuchando ? "stop.fill" : "mic.fill").font(.title2).foregroundStyle(.white).frame(width: 52, height: 52).background(Circle().fill(naranja))
                        }
                        .accessibilityLabel(voz.escuchando ? "Dejar de escuchar" : "Hablar")
                    } else {
                        Button { enviar(texto) } label: { Image(systemName: "arrow.up.circle.fill").font(.system(size: 40)) }.accessibilityLabel("Enviar")
                    }
                }
                .padding()
                .disabled(pensando)
            }
            .navigationTitle("UMA").navigationBarTitleDisplayMode(.inline)
            .toolbar { Button { ajustes = true } label: { Image(systemName: "gearshape") }.accessibilityLabel("Ajustes") }
            .sheet(isPresented: $ajustes) { Ajustes() }
        }
    }

    private func microfono() {
        if voz.escuchando { voz.detener(); return }
        Task {
            guard await voz.permisos() else {
                mensajes.append(Mensaje(deMi: false, texto: "Necesito permiso de micrófono y reconocimiento de voz. Actívalo en Ajustes › UMA."))
                return
            }
            voz.escuchar { enviar($0) }
        }
    }

    private func enviar(_ t: String) {
        let q = t.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !q.isEmpty, !pensando else { return }
        texto = ""
        let historial = mensajes.suffix(6).map { ["de": $0.deMi ? "yo" : "uma", "texto": $0.texto] }
        mensajes.append(Mensaje(deMi: true, texto: q))
        pensando = true
        Task {
            do {
                let r = try await Api.shared.preguntar(q, historial: historial)
                let motor = r.motor == "gemini" ? "Gemini" : r.motor == "ollama" ? "Ollama local" : ""
                let seg = r.segundos.map { String(format: "%.1f s", $0).replacingOccurrences(of: ".", with: ",") } ?? ""
                mensajes.append(Mensaje(deMi: false, texto: r.respuesta, meta: [motor, seg].filter { !$0.isEmpty }.joined(separator: " · ")))
                pensando = false
                if hablar { voz.decir(r.respuesta) }
            } catch ErrorApi.sinSesion {
                pensando = false
                await sesion.salir()
            } catch {
                pensando = false
                mensajes.append(Mensaje(deMi: false, texto: "No pude conectarme: \(error.localizedDescription)"))
            }
        }
    }
}

struct Burbuja: View {
    let m: Mensaje
    var body: some View {
        VStack(alignment: m.deMi ? .trailing : .leading, spacing: 3) {
            Text(m.texto).padding(.horizontal, 13).padding(.vertical, 9)
                .background(m.deMi ? AnyShapeStyle(naranja) : AnyShapeStyle(.thinMaterial), in: RoundedRectangle(cornerRadius: 16))
                .foregroundStyle(m.deMi ? .white : .primary)
            if !m.meta.isEmpty { Text(m.meta).font(.caption2).foregroundStyle(.secondary).padding(.horizontal, 4) }
        }
        .frame(maxWidth: .infinity, alignment: m.deMi ? .trailing : .leading)
    }
}

// MARK: - Ajustes
struct Ajustes: View {
    @EnvironmentObject var sesion: Sesion
    @Environment(\.dismiss) private var cerrar
    @AppStorage("avatar3") private var avatar = EstiloAvatar.tresD.rawValue
    @AppStorage("motor") private var motor = "auto"
    @AppStorage("hablar") private var hablar = true
    @AppStorage("servidor") private var servidor = Api.servidorPorDefecto

    var body: some View {
        NavigationStack {
            Form {
                Section("Avatar") {
                    LazyVGrid(columns: [GridItem(), GridItem()], spacing: 14) {
                        ForEach(EstiloAvatar.allCases) { e in
                            Button { avatar = e.rawValue } label: {
                                VStack {
                                    Avatar(estilo: e, estado: .lista).frame(width: 80)
                                    Text(e.nombre).font(.caption).foregroundStyle(.primary)
                                }
                                .padding(8).frame(maxWidth: .infinity)
                                .overlay(RoundedRectangle(cornerRadius: 14).stroke(avatar == e.rawValue ? naranja : .clear, lineWidth: 2))
                            }
                            .buttonStyle(.plain)
                        }
                    }
                }
                Section("Voz y motor") {
                    Toggle("UMA responde en voz alta", isOn: $hablar)
                    Picker("Motor de IA", selection: $motor) {
                        Text("Automático").tag("auto"); Text("Gemini (rápido)").tag("gemini"); Text("Ollama (sin internet)").tag("ollama")
                    }
                }
                Section {
                    Label("Di «Oye Siri, pregúntale a UMA en Elite Retail»", systemImage: "waveform")
                    Text("Funciona con el iPhone bloqueado. Siri te pide la pregunta y UMA te responde en voz alta.").font(.footnote).foregroundStyle(.secondary)
                } header: { Text("Siri") }
                Section("Conexión") {
                    TextField("Servidor", text: $servidor).textInputAutocapitalization(.never).autocorrectionDisabled()
                    if let y = sesion.yo { LabeledContent("Sesión", value: "\(y.nombre) · \(y.rol)") }
                    LabeledContent("Versión", value: (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String) ?? "")
                    Button("Cerrar sesión", role: .destructive) { Task { await sesion.salir(); cerrar() } }
                }
            }
            .navigationTitle("Ajustes").navigationBarTitleDisplayMode(.inline)
            .toolbar { Button("Listo") { cerrar() } }
        }
    }
}
