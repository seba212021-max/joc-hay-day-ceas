import FarmCore
import SpriteKit
import SwiftUI

/// Singurul punct de intrare al jocului. Aplicația de ceas doar îl afișează.
public struct FermaRootView: View {
    @State private var scene = ProbeScene(size: CGSize(width: 208, height: 248))
    public init() {}
    public var body: some View {
        SpriteView(scene: scene, preferredFramesPerSecond: 60).ignoresSafeArea()
    }
}

final class ProbeScene: SKScene {
    private let fps = SKLabelNode(fontNamed: "AvenirNext-Bold")
    private var last = 0.0, frames = 0, since = 0.0
    override func sceneDidLoad() {
        backgroundColor = SKColor(red: 0.53, green: 0.76, blue: 0.29, alpha: 1)
        fps.fontSize = 18; fps.position = CGPoint(x: size.width / 2, y: 40); addChild(fps)
        guard let url = Bundle.module.url(forResource: "proba", withExtension: "png", subdirectory: "Arta"),
              let image = UIImage(contentsOfFile: url.path) else { fps.text = "lipsă imagine"; return }
        let hen = SKSpriteNode(texture: SKTexture(image: image)); hen.setScale(1.2)
        hen.position = CGPoint(x: size.width / 2, y: size.height / 2); addChild(hen)
        let jump = SKAction.sequence([.moveBy(x: 0, y: 26, duration: 0.24), .moveBy(x: 0, y: -26, duration: 0.2), .scaleY(to: 1.02, duration: 0.07), .scaleY(to: 1.2, duration: 0.1), .wait(forDuration: 0.25)])
        hen.run(.repeatForever(jump))
    }
    override func update(_ now: TimeInterval) {
        frames += 1
        if since == 0 { since = now }
        if now - since >= 1 { fps.text = "\(Int((Double(frames) / (now - since)).rounded())) FPS"; frames = 0; since = now }
    }
}
