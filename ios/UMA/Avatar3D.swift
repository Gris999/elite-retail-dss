import SwiftUI
import SceneKit

/// UMA en 3D: cabeza brillante con visor, ojos de luz y antenas. Flota, mira alrededor, parpadea,
/// mueve la boca al hablar, late al escuchar y gira los ojos al pensar. Se puede girar con el dedo.
struct Avatar3D: UIViewRepresentable {
    var estado: EstadoUMA

    func makeCoordinator() -> Escena { Escena() }

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.scene = context.coordinator.escena
        v.backgroundColor = .clear
        v.allowsCameraControl = false
        v.antialiasingMode = .multisampling4X
        v.isPlaying = true
        v.rendersContinuously = true
        let pan = UIPanGestureRecognizer(target: context.coordinator, action: #selector(Escena.girar(_:)))
        v.addGestureRecognizer(pan)
        return v
    }

    func updateUIView(_ v: SCNView, context: Context) { context.coordinator.poner(estado) }

    final class Escena: NSObject {
        let escena = SCNScene()
        private let raiz = SCNNode(), cabeza = SCNNode(), boca = SCNNode()
        private var ojos: [SCNNode] = []
        private var actual: EstadoUMA?

        private func mat(_ c: UIColor, brillo: CGFloat = 0, metal: CGFloat = 0.2, rugoso: CGFloat = 0.25) -> SCNMaterial {
            let m = SCNMaterial()
            m.lightingModel = .physicallyBased
            m.diffuse.contents = c
            m.metalness.contents = metal
            m.roughness.contents = rugoso
            if brillo > 0 { m.emission.contents = c.withAlphaComponent(brillo) }
            return m
        }

        override init() {
            super.init()
            let naranja = UIColor(red: 0.93, green: 0.38, blue: 0.08, alpha: 1)
            let luzOjo = UIColor(red: 1, green: 0.78, blue: 0.45, alpha: 1)

            // Cámara y luces
            let cam = SCNNode(); cam.camera = SCNCamera(); cam.camera?.fieldOfView = 32; cam.position = SCNVector3(0, 0.05, 4.2)
            escena.rootNode.addChildNode(cam)
            let amb = SCNNode(); amb.light = SCNLight(); amb.light?.type = .ambient; amb.light?.intensity = 350
            let key = SCNNode(); key.light = SCNLight(); key.light?.type = .directional; key.light?.intensity = 1100
            key.eulerAngles = SCNVector3(-0.6, 0.5, 0)
            let rim = SCNNode(); rim.light = SCNLight(); rim.light?.type = .omni; rim.light?.intensity = 600
            rim.light?.color = UIColor(red: 1, green: 0.6, blue: 0.3, alpha: 1); rim.position = SCNVector3(-2, 1.5, -2)
            [amb, key, rim].forEach(escena.rootNode.addChildNode)
            escena.lightingEnvironment.contents = UIColor(white: 0.55, alpha: 1)
            escena.lightingEnvironment.intensity = 1.2

            // Cabeza
            let casco = SCNSphere(radius: 0.9); casco.segmentCount = 72
            casco.materials = [mat(naranja, metal: 0.35, rugoso: 0.18)]
            cabeza.geometry = casco
            cabeza.scale = SCNVector3(1, 0.92, 0.95)

            // Visor oscuro
            let visor = SCNNode(geometry: SCNSphere(radius: 0.9))
            visor.geometry?.materials = [mat(UIColor(white: 0.06, alpha: 1), metal: 0.6, rugoso: 0.08)]
            visor.scale = SCNVector3(0.78, 0.56, 0.42); visor.position = SCNVector3(0, -0.02, 0.54)
            cabeza.addChildNode(visor)

            // Ojos de luz
            for x in [-0.27, 0.27] {
                let o = SCNNode(geometry: SCNCapsule(capRadius: 0.075, height: 0.26))
                o.geometry?.materials = [mat(luzOjo, brillo: 1, metal: 0, rugoso: 0.4)]
                o.position = SCNVector3(Float(x), 0.06, 0.9)
                cabeza.addChildNode(o); ojos.append(o)
            }
            // Boca
            boca.geometry = SCNCapsule(capRadius: 0.035, height: 0.24)
            boca.geometry?.materials = [mat(luzOjo, brillo: 1, metal: 0, rugoso: 0.4)]
            boca.eulerAngles.z = .pi / 2; boca.position = SCNVector3(0, -0.2, 0.88)
            cabeza.addChildNode(boca)

            // Orejas y antenas
            for x in [-0.9, 0.9] {
                let oreja = SCNNode(geometry: SCNCylinder(radius: 0.2, height: 0.14))
                oreja.geometry?.materials = [mat(UIColor(white: 0.95, alpha: 1), metal: 0.1, rugoso: 0.3)]
                oreja.eulerAngles.z = .pi / 2; oreja.position = SCNVector3(Float(x), 0, 0)
                cabeza.addChildNode(oreja)
            }
            let palo = SCNNode(geometry: SCNCylinder(radius: 0.025, height: 0.35))
            palo.geometry?.materials = [mat(.lightGray, metal: 0.8, rugoso: 0.2)]; palo.position = SCNVector3(0, 0.95, 0)
            let bola = SCNNode(geometry: SCNSphere(radius: 0.085))
            bola.geometry?.materials = [mat(luzOjo, brillo: 1)]; bola.position = SCNVector3(0, 1.15, 0)
            bola.runAction(.repeatForever(.sequence([.fadeOpacity(to: 0.4, duration: 0.9), .fadeOpacity(to: 1, duration: 0.9)])))
            [palo, bola].forEach(cabeza.addChildNode)

            // Anillo flotante
            let aro = SCNNode(geometry: SCNTorus(ringRadius: 1.15, pipeRadius: 0.012))
            aro.geometry?.materials = [mat(luzOjo, brillo: 0.8)]; aro.eulerAngles = SCNVector3(0.22, 0, 0.12); aro.position.y = -0.35
            let giro = SCNNode(); giro.addChildNode(aro)
            giro.runAction(.repeatForever(.rotateBy(x: 0, y: .pi * 2, z: 0, duration: 8)))
            raiz.addChildNode(giro)

            raiz.addChildNode(cabeza)
            escena.rootNode.addChildNode(raiz)

            // Flotar y mirar alrededor
            raiz.runAction(.repeatForever(.sequence([.moveBy(x: 0, y: 0.06, z: 0, duration: 1.6), .moveBy(x: 0, y: -0.06, z: 0, duration: 1.6)])))
            parpadeo()
        }

        private func parpadeo() {
            let cerrar = SCNAction.customAction(duration: 0.08) { n, _ in n.scale.y = 0.12 }
            let abrir = SCNAction.customAction(duration: 0.08) { n, _ in n.scale.y = 1 }
            let p = SCNAction.repeatForever(.sequence([.wait(duration: 3.2, withRange: 2), cerrar, .wait(duration: 0.09), abrir]))
            ojos.forEach { $0.runAction(p, forKey: "parpadeo") }
        }

        func poner(_ e: EstadoUMA) {
            guard e != actual else { return }
            actual = e
            cabeza.removeAction(forKey: "estado"); boca.removeAction(forKey: "boca"); raiz.removeAction(forKey: "pulso")
            boca.scale = SCNVector3(1, 1, 1)
            switch e {
            case .lista:
                cabeza.runAction(.repeatForever(.sequence([.rotateTo(x: 0, y: 0.25, z: 0.03, duration: 2.2, usesShortestUnitArc: true),
                                                          .rotateTo(x: 0.05, y: -0.25, z: -0.03, duration: 2.2, usesShortestUnitArc: true)])), forKey: "estado")
            case .escucha:
                cabeza.runAction(.rotateTo(x: -0.08, y: 0, z: 0.12, duration: 0.3, usesShortestUnitArc: true), forKey: "estado")
                raiz.runAction(.repeatForever(.sequence([.scale(to: 1.06, duration: 0.35), .scale(to: 1, duration: 0.35)])), forKey: "pulso")
            case .piensa:
                cabeza.runAction(.repeatForever(.sequence([.rotateTo(x: -0.2, y: 0.35, z: 0, duration: 0.8, usesShortestUnitArc: true),
                                                          .rotateTo(x: -0.2, y: -0.35, z: 0, duration: 0.8, usesShortestUnitArc: true)])), forKey: "estado")
            case .habla:
                cabeza.runAction(.rotateTo(x: 0, y: 0, z: 0, duration: 0.25, usesShortestUnitArc: true), forKey: "estado")
                boca.runAction(.repeatForever(.sequence([.customAction(duration: 0.12) { n, _ in n.scale = SCNVector3(1, 1, 1) ; n.scale.x = Float.random(in: 2...4.5) },
                                                         .customAction(duration: 0.1) { n, _ in n.scale.x = 1 }])), forKey: "boca")
            }
        }

        @objc func girar(_ g: UIPanGestureRecognizer) {
            let t = g.translation(in: g.view)
            raiz.eulerAngles.y = Float(t.x) * 0.012
            raiz.eulerAngles.x = Float(t.y) * 0.006
            if g.state == .ended {
                raiz.runAction(.rotateTo(x: 0, y: 0, z: 0, duration: 0.6, usesShortestUnitArc: true))
            }
        }
    }
}
