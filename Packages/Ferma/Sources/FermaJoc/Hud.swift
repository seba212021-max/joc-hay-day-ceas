import FarmCore
import SwiftUI

struct Hud: View {
    let session: Session, onExit: (() -> Void)?
    var body: some View {
        let f = session.farm, hint = session.hint
        ZStack {
            VStack(spacing: 2) {
                HStack(alignment: .top, spacing: 3) {
                    ZStack { Pic("ui_stea", 42); Ink("\(f.level)", 15) }.background(Circle().trim(from: 0, to: f.levelProgress()).stroke(Paint.gold, style: .init(lineWidth: 4, lineCap: .round)).rotationEffect(.degrees(-90)).padding(1)).accessibilityElement(children: .ignore).accessibilityLabel("Level \(f.level)")
                    VStack(alignment: .leading, spacing: -1) { HStack(spacing: 2) { Pic("ui_moneda", 18); Ink(short(f.coins), 14) }.accessibilityElement(children: .ignore).accessibilityLabel("\(f.coins) coins"); HStack(spacing: 2) { Pic("ui_diamant", 16); Ink("\(f.gems)", 12) }.accessibilityElement(children: .ignore).accessibilityLabel("\(f.gems) diamonds") }
                    Spacer()
                }.padding(.leading, 14).padding(.top, 8).opacity(session.dragging ? 0 : 1).animation(.easeOut(duration: 0.2), value: session.dragging)
                if let t = session.toast ?? hint?.text { Ink(t, 13).multilineTextAlignment(.center).padding(.horizontal, 11).padding(.vertical, 5).background(Capsule().fill(LinearGradient(colors: [Paint.wood, Paint.bark], startPoint: .top, endPoint: .bottom))).overlay(Capsule().strokeBorder(Paint.cream, lineWidth: 1.5).padding(1.5)).overlay(Capsule().strokeBorder(Paint.ink, lineWidth: 1.5)).padding(.horizontal, 10).transition(.scale.combined(with: .opacity)).accessibilityIdentifier("mesaj") }
                if f.settings.showFPS { Ink(String(format: "%.0f FPS", session.fps), 11, session.fps >= 59 ? .green : .orange) }
                Spacer()
            }.allowsHitTesting(false)
            VStack { Spacer()
                if let g = session.ghost { HStack(spacing: 26) { Knob("ui_x", "Cancel", .rosu, side: 48) { session.cancel() }; Knob("ui_bifa", "Place here", g.ok ? .verde : .gri, side: 48) { session.confirm() } } }
                else if session.tray.isEmpty { bottom(f) } else { trayBar(hint?.tool) }
            }.padding(.bottom, 6).opacity(session.dragging && session.ghost == nil ? 0 : 1).animation(.easeOut(duration: 0.2), value: session.dragging)
        }.animation(.spring(duration: 0.25), value: session.toast ?? hint?.text).animation(.spring(duration: 0.22), value: session.tray)
    }
    @ViewBuilder private func bottom(_ f: Farm) -> some View {
        if f.tutorial >= Engine.tutorialEnd {
            HStack { Knob("ui_casa", "Menu", .galben) { session.open(.menu) }; Spacer(); if session.waiting > 0 { Knob("ui_clopot", "What's ready", .verde, badge: "\(session.waiting)") { session.next() } } }.padding(.horizontal, 16)
        } else if let onExit { HStack { Knob("ui_inapoi", "Exit game", action: onExit); Spacer() }.padding(.horizontal, 16) }
    }
    /// Tava: alegi unealta, apoi treci cu degetul peste câmp.
    private func trayBar(_ lead: Tool?) -> some View {
        let thing: Thing? = { if case .thing(let id)? = session.picked { return session.farm.thing(id) }; return nil }()
        return ScrollView(.horizontal) { HStack(spacing: 5) {
            ForEach(session.tray, id: \.self) { t in let id = t.icon(session.farm, on: thing), n = count(t, id)
                Knob(id, Tool.title(id), session.held == t ? .galben : .crem, side: 46, badge: n.map { $0 == 0 ? "+" : "\($0)" }, faded: n == 0) { choose(t, id) }
                    .overlay(alignment: .top) { if lead == t && session.held == nil { Pic("fx_indica", 26).offset(y: -24).phaseAnimator([0, 1]) { v, p in v.offset(y: p == 0 ? -4 : 3) } animation: { _ in .easeInOut(duration: 0.4) } } }
            }
            Knob("ui_x", "Close", .rosu, side: 40) { session.dismiss() }
        }.padding(.horizontal, 16).padding(.top, 26).padding(.bottom, 2) }.scrollIndicators(.hidden).scrollClipDisabled()
    }
    private func count(_ t: Tool, _ id: String) -> Int? { switch t { case .sickle, .basket: return nil; default: return session.farm.count(id) } }
    private func choose(_ t: Tool, _ id: String) {
        if session.farm.count(id) == 0 { switch t { case .seed(let c): guard session.act(.buySeed(c)) else { return }; case .clear, .saw: guard session.act(.buyTool(id)) else { return }; case .feed: session.say("Make \(Tool.title(id).lowercased()) at the windmill"); session.buzz(.failure, true); return; default: break } }
        session.held = session.held == t ? nil : t; session.buzz(.click); session.sound.play("atinge", 0.5)
        if case .clear = t, case .obstacle(let k)? = session.picked, session.held == t { let o = Content.shared.land.obstacles[k]; session.use(Double(o.x) + 0.5, Double(o.y) + 0.5) }
    }
}
extension Tool { static func title(_ id: String) -> String { id == "secera" ? "Sickle" : id == "cos" ? "Basket" : Content.shared.name(id) } }
