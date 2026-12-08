import Foundation
import Security

struct Respuesta: Decodable { let respuesta: String; let motor: String?; let herramientas: [String]?; let segundos: Double? }
struct Yo: Decodable { let usuario: String; let rol: String; let nombre: String; let csrf: String? }

enum ErrorApi: LocalizedError {
    case sinSesion, servidor(String)
    var errorDescription: String? {
        switch self {
        case .sinSesion: return "Tu sesión terminó. Vuelve a entrar."
        case .servidor(let m): return m
        }
    }
}

/// Habla con el servidor de Elite Retail (Caddy HTTPS en la Wi-Fi). Confía solo en la autoridad local de Caddy que va dentro de la app.
final class Api: NSObject, URLSessionDelegate, @unchecked Sendable {
    static let shared = Api()
    static let servidorPorDefecto = "https://192.168.0.14"
    /// Direcciones conocidas de la Mac: su nombre en la red (sirve en cualquier Wi-Fi), la IP de casa y el hotspot del iPhone.
    static let conocidos = ["https://MacBook-Air-de-Pedro.local", "https://192.168.0.14", "https://172.20.10.2"]

    /// Prueba rápido (3 s) el servidor guardado y, si no contesta, las direcciones conocidas. Se queda con la primera que responde.
    func buscarServidor() async {
        let guardado = UserDefaults.standard.string(forKey: "servidor") ?? Api.servidorPorDefecto
        let c = URLSessionConfiguration.ephemeral
        c.timeoutIntervalForRequest = 3
        let rapida = URLSession(configuration: c, delegate: self, delegateQueue: nil)
        defer { rapida.finishTasksAndInvalidate() }
        for s in [guardado] + Api.conocidos.filter({ $0 != guardado }) {
            guard let u = URL(string: s + "/api/salud") else { continue }
            if let (_, r) = try? await rapida.data(from: u), (r as? HTTPURLResponse)?.statusCode == 200 {
                if s != guardado { UserDefaults.standard.set(s, forKey: "servidor") }
                return
            }
        }
    }

    var base: URL { URL(string: UserDefaults.standard.string(forKey: "servidor") ?? Api.servidorPorDefecto) ?? URL(string: Api.servidorPorDefecto)! }
    private var csrf = ""
    private lazy var sesion: URLSession = {
        let c = URLSessionConfiguration.default
        c.httpCookieStorage = .shared
        c.timeoutIntervalForRequest = 90
        return URLSession(configuration: c, delegate: self, delegateQueue: nil)
    }()
    private let raiz: SecCertificate? = {
        guard let u = Bundle.main.url(forResource: "caddy_raiz", withExtension: "der"), let d = try? Data(contentsOf: u) else { return nil }
        return SecCertificateCreateWithData(nil, d as CFData)
    }()

    func urlSession(_ s: URLSession, didReceive ch: URLAuthenticationChallenge) async -> (URLSession.AuthChallengeDisposition, URLCredential?) {
        guard ch.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust, let t = ch.protectionSpace.serverTrust, let r = raiz else {
            return (.performDefaultHandling, nil)
        }
        SecTrustSetAnchorCertificates(t, [r] as CFArray)
        SecTrustSetAnchorCertificatesOnly(t, false)
        return SecTrustEvaluateWithError(t, nil) ? (.useCredential, URLCredential(trust: t)) : (.cancelAuthenticationChallenge, nil)
    }

    private func pedir(_ ruta: String, metodo: String = "GET", cuerpo: [String: Any]? = nil) async throws -> Data {
        var r = URLRequest(url: URL(string: ruta, relativeTo: base.appendingPathComponent("/"))!.absoluteURL)
        r.httpMethod = metodo
        r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        r.setValue(csrf, forHTTPHeaderField: "X-CSRF-Token")
        if let c = cuerpo { r.httpBody = try JSONSerialization.data(withJSONObject: c) }
        let (d, resp) = try await sesion.data(for: r)
        let code = (resp as? HTTPURLResponse)?.statusCode ?? 0
        if code == 401 || (code == 403 && ruta != "api/login") { throw ErrorApi.sinSesion }
        guard (200..<300).contains(code) else {
            let m = (try? JSONSerialization.jsonObject(with: d) as? [String: Any])?["error"] as? String
            throw ErrorApi.servidor(m ?? "Error \(code)")
        }
        return d
    }

    @discardableResult
    func entrar(_ usuario: String, _ clave: String) async throws -> Yo {
        let d = try await pedir("api/login", metodo: "POST", cuerpo: ["usuario": usuario, "clave": clave])
        let y = try JSONDecoder().decode(Yo.self, from: d)
        csrf = y.csrf ?? ""
        Llavero.guardar(usuario: usuario, clave: clave)
        return y
    }

    /// Recupera la sesión guardada; si caducó, vuelve a entrar con el usuario del Llavero.
    func yo() async throws -> Yo {
        do {
            let y = try JSONDecoder().decode(Yo.self, from: try await pedir("api/yo"))
            csrf = y.csrf ?? ""
            return y
        } catch ErrorApi.sinSesion {
            guard let (u, c) = Llavero.leer() else { throw ErrorApi.sinSesion }
            return try await entrar(u, c)
        }
    }

    func preguntar(_ p: String, historial: [[String: String]] = []) async throws -> Respuesta {
        let cuerpo: [String: Any] = ["pregunta": p, "historial": historial, "motor": UserDefaults.standard.string(forKey: "motor") ?? "auto"]
        do {
            if csrf.isEmpty { _ = try await yo() }
            return try JSONDecoder().decode(Respuesta.self, from: try await pedir("api/uma", metodo: "POST", cuerpo: cuerpo))
        } catch ErrorApi.sinSesion {
            _ = try await yo()
            return try JSONDecoder().decode(Respuesta.self, from: try await pedir("api/uma", metodo: "POST", cuerpo: cuerpo))
        }
    }

    /// Datos del tablero de cada rol (JSON tal cual).
    func json(_ ruta: String) async throws -> [String: Any] {
        do { return (try JSONSerialization.jsonObject(with: try await pedir(ruta)) as? [String: Any]) ?? [:] }
        catch ErrorApi.sinSesion { _ = try await yo(); return (try JSONSerialization.jsonObject(with: try await pedir(ruta)) as? [String: Any]) ?? [:] }
    }

    func enviar(_ ruta: String, _ cuerpo: [String: Any]) async throws -> [String: Any] {
        if csrf.isEmpty { _ = try await yo() }
        return (try JSONSerialization.jsonObject(with: try await pedir(ruta, metodo: "POST", cuerpo: cuerpo)) as? [String: Any]) ?? [:]
    }
    func lista(_ ruta: String) async throws -> [[String: Any]] {
        (try JSONSerialization.jsonObject(with: try await pedir(ruta)) as? [[String: Any]]) ?? []
    }

    func salir() async {
        _ = try? await pedir("api/logout", metodo: "POST")
        csrf = ""
        Llavero.borrar()
        HTTPCookieStorage.shared.cookies?.forEach { HTTPCookieStorage.shared.deleteCookie($0) }
    }
}

/// Guarda usuario y contraseña cifrados en el Llavero del iPhone (para que Siri funcione sin abrir la app).
enum Llavero {
    private static let servicio = "com.pedroalaca.uma"
    static func guardar(usuario: String, clave: String) {
        borrar()
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: servicio, kSecAttrAccount as String: usuario,
                                kSecValueData as String: Data(clave.utf8), kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly]
        SecItemAdd(q as CFDictionary, nil)
    }
    static func leer() -> (String, String)? {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: servicio,
                                kSecReturnAttributes as String: true, kSecReturnData as String: true, kSecMatchLimit as String: kSecMatchLimitOne]
        var r: AnyObject?
        guard SecItemCopyMatching(q as CFDictionary, &r) == errSecSuccess, let d = r as? [String: Any],
              let u = d[kSecAttrAccount as String] as? String, let c = d[kSecValueData as String] as? Data else { return nil }
        return (u, String(decoding: c, as: UTF8.self))
    }
    static func borrar() {
        SecItemDelete([kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: servicio] as CFDictionary)
    }
}
