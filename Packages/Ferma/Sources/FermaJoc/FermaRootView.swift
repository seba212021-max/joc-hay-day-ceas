import FarmCore
import SpriteKit
import SwiftUI

/// Singurul punct de intrare al jocului. `onExit` apare ca buton de ieșire atunci când jocul stă într-o colecție.
public struct FermaRootView: View {
    private let onExit: (() -> Void)?
    public init(onExit: (() -> Void)? = nil) { self.onExit = onExit }
    public var body: some View { GeometryReader { g in GameView(size: g.size, onExit: onExit) }.ignoresSafeArea() }
}

private struct GameView: View {
    let size: CGSize, onExit: (() -> Void)?
    @State private var session: Session
    @State private var scene: FarmScene
    @State private var crown = 0.0
    @State private var notch = 0
    @State private var down: Date?
    @FocusState private var focused: Bool
    @Environment(\.scenePhase) private var phase
    init(size: CGSize, onExit: (() -> Void)?) {
        self.size = size; self.onExit = onExit; let s = Session()
        _session = State(initialValue: s); _scene = State(initialValue: FarmScene(session: s, size: size.width > 0 ? size : CGSize(width: 208, height: 248)))
    }
    var body: some View {
        ZStack {
            SpriteView(scene: scene, isPaused: phase != .active, preferredFramesPerSecond: 60).gesture(finger)
                .focusable().focused($focused).digitalCrownRotation($crown, from: -1000, through: 1000, by: 1, sensitivity: .low, isContinuous: true, isHapticFeedbackEnabled: false)
                .onChange(of: crown) { _, v in let n = Int((v / 6).rounded()); if n != notch { if scene.zoom(n > notch ? 1 : -1) { session.buzz(.click) }; notch = n } }
            Hud(session: session, onExit: onExit)
        }
        .onAppear { session.onEvents = { [weak scene] in scene?.react($0) }; session.onFocus = { [weak scene] in scene?.look(at: $0) }; session.start(); focused = true }
        .onDisappear { session.stop() }
        .onChange(of: phase) { _, p in if p == .active { session.start() } else { session.pause() } }
    }
    private var finger: some Gesture {
        DragGesture(minimumDistance: 0)
            .onChanged { v in if down == nil { down = v.time; scene.began(v.startLocation) }; if session.held != nil || hypot(v.translation.width, v.translation.height) > 6 { scene.moved(v.location) } }
            .onEnded { v in let still = hypot(v.translation.width, v.translation.height) <= 6; scene.ended(v.location, velocity: v.velocity, tap: still); down = nil }
    }
}
