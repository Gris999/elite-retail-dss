import SwiftUI

enum EstadoUMA { case lista, escucha, piensa, habla }

enum EstiloAvatar: String, CaseIterable, Identifiable {
    case tresD, minimalista, ilustrada, orbe, robot
    var id: String { rawValue }
    var nombre: String {
        switch self {
        case .tresD: return "UMA 3D"
        case .minimalista: return "A · Minimalista"
        case .ilustrada: return "B · Ilustrada"
        case .orbe: return "C · Orbe tipo Siri"
        case .robot: return "D · Mascota robot"
        }
    }
}

let naranja = Color(red: 0.76, green: 0.25, blue: 0.05)
let naranjaClaro = Color(red: 0.98, green: 0.57, blue: 0.24)

/// Avatar animado: parpadea, mira de lado a lado al pensar, late al escuchar y mueve la boca al hablar.
struct Avatar: View {
    var estilo: EstiloAvatar
    var estado: EstadoUMA

    var body: some View {
        if estilo == .tresD { Avatar3D(estado: estado).aspectRatio(1, contentMode: .fit).accessibilityLabel("UMA") } else { plano }
    }

    private var plano: some View {
        TimelineView(.animation) { tl in
            let t = tl.date.timeIntervalSinceReferenceDate
            let parpado = (t.truncatingRemainder(dividingBy: 4.5)) > 4.35 ? 0.12 : 1.0
            let boca = estado == .habla ? 1 + 1.6 * abs(sin(t * 11)) : (estado == .piensa ? 0.5 : 1)
            let mirada = estado == .piensa ? CGFloat(sin(t * 3)) * 0.04 : 0
            let pulso = estado == .escucha ? 1 + 0.06 * sin(t * 6) : 1
            GeometryReader { g in
                let s = min(g.size.width, g.size.height)
                ZStack {
                    switch estilo {
                    case .minimalista: minimalista(s, parpado, boca, mirada)
                    case .ilustrada: ilustrada(s, parpado, boca, mirada)
                    case .orbe, .tresD: orbe(s, t)
                    case .robot: robot(s, parpado, boca, mirada)
                    }
                }
                .frame(width: s, height: s)
                .scaleEffect(pulso)
            }
            .aspectRatio(1, contentMode: .fit)
        }
        .accessibilityLabel("UMA")
    }

    private func ojos(_ s: CGFloat, _ p: Double, _ m: CGFloat, color: Color, sep: CGFloat, y: CGFloat, w: CGFloat) -> some View {
        HStack(spacing: s * sep) {
            Capsule().fill(color).frame(width: s * w, height: s * w * 1.4 * p)
            Capsule().fill(color).frame(width: s * w, height: s * w * 1.4 * p)
        }
        .offset(x: s * m, y: s * y)
    }

    private func minimalista(_ s: CGFloat, _ p: Double, _ b: Double, _ m: CGFloat) -> some View {
        ZStack {
            RoundedRectangle(cornerRadius: s * 0.3).fill(LinearGradient(colors: [Color(red: 0.92, green: 0.35, blue: 0.05), Color(red: 0.6, green: 0.2, blue: 0.07)], startPoint: .topLeading, endPoint: .bottomTrailing))
                .frame(width: s * 0.8, height: s * 0.8)
            ojos(s, p, m, color: .white, sep: 0.14, y: -0.04, w: 0.08)
            Capsule().fill(.white).frame(width: s * 0.2, height: s * 0.035 * b).offset(y: s * 0.16)
        }
    }

    private func ilustrada(_ s: CGFloat, _ p: Double, _ b: Double, _ m: CGFloat) -> some View {
        ZStack {
            Circle().fill(Color(red: 0.99, green: 0.91, blue: 0.84)).frame(width: s * 0.85)
            Ellipse().fill(Color(red: 0.17, green: 0.11, blue: 0.09)).frame(width: s * 0.58, height: s * 0.66).offset(y: -s * 0.02)
            Ellipse().fill(Color(red: 0.96, green: 0.78, blue: 0.64)).frame(width: s * 0.44, height: s * 0.5).offset(y: s * 0.04)
            Ellipse().fill(Color(red: 0.17, green: 0.11, blue: 0.09)).frame(width: s * 0.5, height: s * 0.2).offset(y: -s * 0.2)
            ojos(s, p, m, color: Color(red: 0.17, green: 0.11, blue: 0.09), sep: 0.12, y: 0.03, w: 0.05)
            HStack(spacing: s * 0.2) { Ellipse().fill(.pink.opacity(0.35)); Ellipse().fill(.pink.opacity(0.35)) }.frame(width: s * 0.34, height: s * 0.04).offset(y: s * 0.12)
            Capsule().fill(Color(red: 0.7, green: 0.28, blue: 0.23)).frame(width: s * 0.1, height: s * 0.025 * b).offset(y: s * 0.17)
            Circle().trim(from: 0.55, to: 0.95).stroke(naranja, lineWidth: s * 0.025).frame(width: s * 0.5).offset(y: -s * 0.02)
            Capsule().fill(naranja).frame(width: s * 0.3, height: s * 0.16).offset(y: s * 0.4).clipped()
        }
    }

    private func orbe(_ s: CGFloat, _ t: Double) -> some View {
        let barras = (0..<5).map { i -> CGFloat in
            switch estado {
            case .habla: return 0.08 + 0.14 * abs(CGFloat(sin(t * 9 + Double(i) * 1.3)))
            case .escucha: return 0.06 + 0.06 * abs(CGFloat(sin(t * 5 + Double(i))))
            case .piensa: return 0.05 + 0.05 * abs(CGFloat(sin(t * 2 + Double(i) * 0.6)))
            case .lista: return [0.05, 0.1, 0.16, 0.1, 0.05][i]
            }
        }
        return ZStack {
            Circle().fill(Color(red: 0.08, green: 0.04, blue: 0.03)).frame(width: s * 0.85)
            Circle().stroke(naranjaClaro.opacity(0.3), lineWidth: 1.5).frame(width: s * 0.74)
                .rotationEffect(.degrees(t * 40))
            Circle().fill(RadialGradient(colors: [Color(red: 0.99, green: 0.73, blue: 0.45), Color(red: 0.92, green: 0.35, blue: 0.05), Color(red: 0.49, green: 0.18, blue: 0.07)],
                                         center: UnitPoint(x: 0.4, y: 0.35), startRadius: 2, endRadius: s * 0.3)).frame(width: s * 0.52)
            HStack(spacing: s * 0.035) { ForEach(0..<5) { i in Capsule().fill(.white).frame(width: s * 0.03, height: s * barras[i]) } }
        }
    }

    private func robot(_ s: CGFloat, _ p: Double, _ b: Double, _ m: CGFloat) -> some View {
        ZStack {
            Rectangle().fill(.gray).frame(width: s * 0.02, height: s * 0.1).offset(y: -s * 0.38)
            Circle().fill(naranja).frame(width: s * 0.07).offset(y: -s * 0.43)
            HStack(spacing: s * 0.62) { Capsule().fill(naranja); Capsule().fill(naranja) }.frame(width: s * 0.75, height: s * 0.15)
            RoundedRectangle(cornerRadius: s * 0.22).fill(LinearGradient(colors: [.white, Color(white: 0.83)], startPoint: .top, endPoint: .bottom))
                .frame(width: s * 0.65, height: s * 0.6).shadow(color: .black.opacity(0.12), radius: 6, y: 4)
            RoundedRectangle(cornerRadius: s * 0.15).fill(Color(white: 0.1)).frame(width: s * 0.5, height: s * 0.35)
            ojos(s, p, m, color: naranjaClaro, sep: 0.12, y: -0.03, w: 0.08)
            Capsule().fill(naranjaClaro).frame(width: s * 0.12, height: s * 0.025 * b).offset(y: s * 0.09)
        }
    }
}

#Preview {
    HStack { ForEach(EstiloAvatar.allCases) { Avatar(estilo: $0, estado: .habla).frame(width: 90) } }
}
