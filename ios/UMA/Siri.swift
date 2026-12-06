import AppIntents

/// "Oye Siri, pregúntale a UMA" → Siri pide la pregunta, UMA responde en voz alta. Funciona con el iPhone bloqueado
/// (usa el usuario guardado en el Llavero), sin abrir la app.
struct PreguntarUMA: AppIntent {
    static let title: LocalizedStringResource = "Preguntar a UMA"
    static let description = IntentDescription("Hazle una pregunta a UMA, la asistente de Elite Retail.")
    static let openAppWhenRun = false
    static let authenticationPolicy: IntentAuthenticationPolicy = .alwaysAllowed

    @Parameter(title: "Pregunta", requestValueDialog: IntentDialog("¿Qué quieres preguntarle a UMA?"))
    var pregunta: String

    func perform() async throws -> some IntentResult & ProvidesDialog {
        do {
            let r = try await Api.shared.preguntar(pregunta)
            return .result(dialog: IntentDialog(stringLiteral: r.respuesta))
        } catch ErrorApi.sinSesion {
            return .result(dialog: "Primero abre la app UMA e inicia sesión.")
        } catch {
            return .result(dialog: "No pude conectarme con el servidor de Elite Retail. Revisa que estés en la misma Wi-Fi.")
        }
    }
}

struct AtajosUMA: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(intent: PreguntarUMA(),
                    phrases: ["Pregúntale a UMA en \(.applicationName)", "Pregúntale a \(.applicationName)", "Oye UMA de \(.applicationName)", "Preguntar a \(.applicationName)"],
                    shortTitle: "Preguntar a UMA",
                    systemImageName: "waveform")
    }
}
