import AVFoundation
import Speech

/// Escuchar (voz → texto, en el iPhone) y hablar (texto → voz).
@MainActor
final class Voz: NSObject, ObservableObject, AVSpeechSynthesizerDelegate {
    @Published var escuchando = false
    @Published var hablando = false
    @Published var parcial = ""

    private let reconocedor = SFSpeechRecognizer(locale: Locale(identifier: "es-ES"))
    private let motor = AVAudioEngine()
    private var pedido: SFSpeechAudioBufferRecognitionRequest?
    private var tarea: SFSpeechRecognitionTask?
    private let sintetizador = AVSpeechSynthesizer()
    private var alTerminarHabla: (() -> Void)?

    override init() {
        super.init()
        sintetizador.delegate = self
    }

    func permisos() async -> Bool {
        let voz = await withCheckedContinuation { c in SFSpeechRecognizer.requestAuthorization { c.resume(returning: $0 == .authorized) } }
        let mic = await AVAudioApplication.requestRecordPermission()
        return voz && mic
    }

    /// Escucha hasta que haya 1,5 s de silencio y entrega el texto.
    func escuchar(alTerminar: @escaping (String) -> Void) {
        guard !escuchando, let reconocedor, reconocedor.isAvailable else { return }
        callar()
        let sesion = AVAudioSession.sharedInstance()
        try? sesion.setCategory(.playAndRecord, mode: .measurement, options: [.duckOthers, .defaultToSpeaker])
        try? sesion.setActive(true, options: .notifyOthersOnDeactivation)
        let p = SFSpeechAudioBufferRecognitionRequest()
        p.shouldReportPartialResults = true
        pedido = p
        let entrada = motor.inputNode
        entrada.removeTap(onBus: 0)
        entrada.installTap(onBus: 0, bufferSize: 1024, format: entrada.outputFormat(forBus: 0)) { b, _ in p.append(b) }
        motor.prepare()
        do { try motor.start() } catch { return }
        escuchando = true
        parcial = ""
        var silencio: Timer?
        tarea = reconocedor.recognitionTask(with: p) { [weak self] r, e in
            Task { @MainActor in
                guard let self else { return }
                if let r { self.parcial = r.bestTranscription.formattedString }
                silencio?.invalidate()
                let fin = { [weak self] in
                    guard let self, self.escuchando else { return }
                    let texto = self.parcial
                    self.detener()
                    if !texto.isEmpty { alTerminar(texto) }
                }
                if e != nil || (r?.isFinal ?? false) { fin(); return }
                silencio = Timer.scheduledTimer(withTimeInterval: 1.5, repeats: false) { _ in Task { @MainActor in fin() } }
            }
        }
    }

    func detener() {
        motor.stop()
        motor.inputNode.removeTap(onBus: 0)
        pedido?.endAudio()
        tarea?.cancel()
        pedido = nil
        tarea = nil
        escuchando = false
    }

    func decir(_ texto: String, alTerminar: (() -> Void)? = nil) {
        let limpio = texto.replacingOccurrences(of: "£", with: "").replacingOccurrences(of: " M", with: " millones de libras")
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio)
        try? AVAudioSession.sharedInstance().setActive(true)
        let u = AVSpeechUtterance(string: limpio)
        let voces = AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix("es") }
        u.voice = voces.first { $0.quality == .premium } ?? voces.first { $0.quality == .enhanced } ?? AVSpeechSynthesisVoice(language: "es-ES")
        u.rate = AVSpeechUtteranceDefaultSpeechRate * 1.05
        alTerminarHabla = alTerminar
        hablando = true
        sintetizador.speak(u)
    }

    func callar() {
        if sintetizador.isSpeaking { sintetizador.stopSpeaking(at: .immediate) }
        hablando = false
    }

    nonisolated func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish u: AVSpeechUtterance) {
        Task { @MainActor in
            self.hablando = false
            self.alTerminarHabla?()
            self.alTerminarHabla = nil
        }
    }
}
