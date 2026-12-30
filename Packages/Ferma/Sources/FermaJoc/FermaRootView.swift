import FarmCore
import SpriteKit
import SwiftUI

/// Singurul punct de intrare al jocului. `onExit` apare ca buton de ieșire atunci când jocul stă într-o colecție.
public struct FermaRootView: View {
    private enum Run: Equatable { case game, test }
    private let onExit: (() -> Void)?, demo: String?, link: (any FermaLink)?
    @State private var run = Run.game; @State private var report: String?
    /// `demo` pornește o fermă demonstrativă (vezi `Demo.names`) într-un dosar temporar, fără să atingă salvarea. `link` este puntea spre iPhone.
    public init(onExit: (() -> Void)? = nil, demo: String? = nil, link: (any FermaLink)? = nil) { self.onExit = onExit; self.demo = demo; self.link = link }
    public var body: some View {
        GeometryReader { g in
            if run == .game { GameView(size: g.size, onExit: onExit, demo: demo, link: link, seconds: nil, report: report) { _ in report = nil; run = .test }.id("joc") }
            else { GameView(size: g.size, onExit: nil, demo: "plina", link: nil, seconds: 180, report: nil) { report = $0; run = .game }.id("test") }
        }.ignoresSafeArea()
    }
}

/// Sesiunea și scena se fac o singură dată, când apare ecranul, și dispar cu el.
@MainActor private final class Game { let session: Session, scene: FarmScene; init(_ s: Session, _ size: CGSize) { session = s; scene = FarmScene(session: s, size: size.width > 0 ? size : CGSize(width: 208, height: 248)) } }

private struct GameView: View {
    let size: CGSize, onExit: (() -> Void)?, demo: String?, link: (any FermaLink)?, seconds: Double?, report: String?, finish: (String) -> Void
    @State private var game: Game?
    @State private var crown = 0.0
    @State private var notch = 0
    @State private var down = false
    @State private var hold: Task<Void, Never>?
    @State private var begun = Date()
    @FocusState private var focused: Bool
    @Environment(\.scenePhase) private var phase
    var body: some View {
        ZStack { Color(red: 0.62, green: 0.78, blue: 0.22); if let g = game { content(g.session, g.scene).environment(\.icons, g.session.icons) } }
            .onAppear { if game == nil { let g = Game(Session(demo: demo, link: link), size); if let report { g.session.panel = .report(report) }; game = g; begin(g) } }
            .onDisappear { hold?.cancel(); game?.session.stop(); game?.scene.teardown(); game = nil }
            .onChange(of: phase) { _, p in guard let g = game else { return }; if p == .active { g.session.start() } else { g.session.pause() } }
    }
    private func begin(_ g: Game) {
        let s = g.session, scene = g.scene; s.onEvents = { [weak scene] in scene?.react($0) }; s.onFocus = { [weak scene] in scene?.look(at: $0) }; s.start(); focused = true
        if demo == "auto" {
            s.autoplay(); let start = Date(), log = FileManager.default.temporaryDirectory.appendingPathComponent("auto.txt")
            Task { @MainActor [weak scene, weak s] in var t = ""; while let scene, let s { t += String(format: "%.0f s  %.0f MB  %.0f FPS  nivel %d  noduri %d  desenări %d (%@)\n", Date().timeIntervalSince(start), memory(), scene.meter.fps, s.farm.level, scene.tally().nodes, scene.tally().groups, scene.tally().bands); try? t.write(to: log, atomically: true, encoding: .utf8); try? await Task.sleep(for: .seconds(20)) } }
        }
        guard let seconds else { return }; begun = Date(); s.autoplay(); scene.meter.run = Meter.Run()
        s.route = { t in let a = t * 0.11, c = Iso.point(19 + 5.5 * cos(a * 2.1), 19 + 6 * sin(a * 1.7)); return (c.x, c.y) }
        Task { @MainActor [weak scene] in
            for k in 0..<Int(seconds / 5) { try? await Task.sleep(for: .seconds(5)); guard scene != nil else { return }; _ = scene?.zoom(k % 4 < 2 ? 1 : -1) }
            if let r = scene?.meter.run { finish(r.text + String(format: "\nmemorie %.0f MB", memory()) + (ProcessInfo.processInfo.isLowPowerModeEnabled ? "\nmod economic: pornit" : "") + (ProcessInfo.processInfo.thermalState.rawValue > 1 ? "\nceas supraîncălzit" : "")) }
        }
    }
    @ViewBuilder private func content(_ session: Session, _ scene: FarmScene) -> some View {
        SpriteView(scene: scene, isPaused: phase != .active || (session.panel != nil && seconds == nil), preferredFramesPerSecond: 60).gesture(finger(session, scene))
            .focusable(session.panel == nil).focused($focused).digitalCrownRotation($crown, from: -1000, through: 1000, by: 1, sensitivity: .low, isContinuous: true, isHapticFeedbackEnabled: false)
            .onChange(of: crown) { _, v in let n = Int((v / 6).rounded()); if n != notch { if scene.zoom(n > notch ? 1 : -1) { session.buzz(.click) }; notch = n } }
            .accessibilityElement().accessibilityLabel("Ferma").accessibilityValue("\(session.farm.counters["recoltat"] ?? 0)").accessibilityIdentifier("harta")
        Hud(session: session, onExit: onExit).opacity(session.panel == nil ? 1 : 0).allowsHitTesting(session.panel == nil).accessibilityHidden(session.panel != nil)
        if let p = session.panel {
            Color.clear.frame(width: 0, height: 0).onChange(of: p, initial: true) { _, v in if v == .diagnostics { scene.figures() } }
            PanelView(session: session, panel: p, onExit: onExit) { finish("") }.transition(.scale(scale: 0.85).combined(with: .opacity)).onDisappear { focused = true }
            if let t = session.toast { VStack { Spacer(); Ink(t, 13).multilineTextAlignment(.center).padding(.horizontal, 12).padding(.vertical, 6).background(Capsule().fill(Paint.bark)).overlay(Capsule().strokeBorder(Paint.cream, lineWidth: 1.5)).padding(.bottom, 22).padding(.horizontal, 12) }.allowsHitTesting(false).transition(.move(edge: .bottom)) }
        }
        if let f = session.incoming { Board(title: "Fermă primită", close: { session.incoming = nil }) { _ in Card { VStack(spacing: 6) { Note("Nivelul \(f.level), \(f.coins) monede", 14); Note("Înlocuiește ferma de pe ceas?", 13).multilineTextAlignment(.center); Plank("Înlocuiește", .rosu) { session.accept() }; Plank("Păstreaz-o pe a mea", .verde) { session.incoming = nil } } } } }
        if let seconds { TimelineView(.periodic(from: .now, by: 1)) { t in VStack { Spacer(); Ink("Test: \(span(max(0, seconds - t.date.timeIntervalSince(begun))))", 13); Plank("Oprește", .rosu) { finish("Test oprit") } }.padding(.bottom, 12) } }
    }
    private func finger(_ session: Session, _ scene: FarmScene) -> some Gesture {
        DragGesture(minimumDistance: 0)
            .onChanged { v in
                guard seconds == nil else { return }; let far = hypot(v.translation.width, v.translation.height) > 7
                if !down { down = true; scene.began(v.startLocation); hold = Task { @MainActor in try? await Task.sleep(for: .seconds(0.55)); if !Task.isCancelled { scene.held(v.startLocation) } } }
                if far { hold?.cancel() }; if session.held != nil || session.ghost != nil || far { scene.moved(v.location) }
            }
            .onEnded { v in guard seconds == nil else { return }; hold?.cancel(); down = false; let still = hypot(v.translation.width, v.translation.height) <= 7; scene.ended(v.location, velocity: v.velocity, tap: still) }
    }
}
