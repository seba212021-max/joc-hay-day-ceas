import FarmCore
import SwiftUI

/// Text alb cu contur închis, citeț peste orice fundal.
struct Ink: View {
    let text: String, size: CGFloat
    init(_ t: String, _ s: CGFloat) { text = t; size = s }
    var body: some View {
        let t = Text(text).font(.system(size: size, weight: .heavy, design: .rounded)).monospacedDigit()
        ZStack { ForEach(0..<8, id: \.self) { k in t.foregroundStyle(Paint.ink).offset(x: 1.2 * cos(Double(k) * .pi / 4), y: 1.2 * sin(Double(k) * .pi / 4)) }; t.foregroundStyle(.white) }.accessibilityElement().accessibilityLabel(text)
    }
}
enum Paint { static let ink = Color(red: 0.29, green: 0.16, blue: 0.08), cream = Color(red: 1, green: 0.94, blue: 0.79), gold = Color(red: 1, green: 0.79, blue: 0.23), wood = Color(red: 0.72, green: 0.44, blue: 0.21) }
/// Buton rotund pictat: chenar gros, fundal crem, umbră scurtă. Ținta are cel puțin 40 de puncte.
struct Knob<Label: View>: View {
    var on = false, name: String; let action: () -> Void; @ViewBuilder let label: Label
    var body: some View {
        Button(action: action) { label.frame(width: 40, height: 40).background(Circle().fill(LinearGradient(colors: on ? [Paint.gold, .orange] : [.white, Paint.cream], startPoint: .top, endPoint: .bottom))).overlay(Circle().strokeBorder(Paint.wood, lineWidth: 3)).overlay(Circle().strokeBorder(Paint.ink, lineWidth: 1)).shadow(color: Paint.ink.opacity(0.35), radius: 0, y: 2) }
            .buttonStyle(.plain).accessibilityLabel(name)
    }
}
/// Desenul unui produs din atlasul de icoane; până există imaginea se vede numele scurt.
struct Pic: View {
    let id: String, side: CGFloat
    var body: some View { if let i = Icons.shared[id] { Image(uiImage: i).resizable().scaledToFit().frame(width: side, height: side) } else { Text(Content.shared.name(id).prefix(4)).font(.system(size: 12, weight: .heavy, design: .rounded)).foregroundStyle(Paint.ink) } }
}
@MainActor final class Icons {
    static let shared = Icons(); private var cache: [String: UIImage] = [:]
    subscript(_ id: String) -> UIImage? { if let i = cache[id] { return i }; let i = Atlas.image("i_" + id, "png"); cache[id] = i; return i }
    func clear() { cache = [:] }
}

struct Hud: View {
    let session: Session, onExit: (() -> Void)?
    var body: some View {
        let f = session.farm
        ZStack {
            VStack { HStack(alignment: .top) {
                ZStack { Circle().fill(Paint.cream); Circle().trim(from: 0, to: f.levelProgress()).stroke(Paint.gold, style: .init(lineWidth: 5, lineCap: .round)).rotationEffect(.degrees(-90)).padding(3); Circle().strokeBorder(Paint.ink, lineWidth: 1); Ink("\(f.level)", 15) }.frame(width: 36, height: 36).accessibilityLabel("Nivelul \(f.level)")
                VStack(alignment: .leading, spacing: 0) { Ink("\(f.coins)", 14).accessibilityLabel("\(f.coins) monede"); Ink("\(f.gems)", 12).accessibilityLabel("\(f.gems) diamante") }
                Spacer()
            }.padding(.leading, 16).padding(.top, 12); Spacer() }.allowsHitTesting(false)
            VStack { Spacer(); if session.tray.isEmpty { HStack { if let onExit { Knob(name: "Ieși din joc", action: onExit) { Image(systemName: "xmark").foregroundStyle(Paint.ink) } }; Spacer(); if session.waiting > 0 { Knob(on: true, name: "Ce e gata") { session.next() } label: { Ink("\(session.waiting)", 17) } } }.padding(.horizontal, 14) } else { trayBar } }.padding(.bottom, 10)
            if let t = session.toast { VStack { Ink(t, 13).multilineTextAlignment(.center).padding(.horizontal, 10).padding(.vertical, 5).background(Capsule().fill(Paint.wood)).overlay(Capsule().strokeBorder(Paint.ink, lineWidth: 1.5)); Spacer() }.padding(.top, 54).padding(.horizontal, 12).transition(.move(edge: .top).combined(with: .opacity)).allowsHitTesting(false) }
        }.animation(.spring(duration: 0.25), value: session.toast).animation(.spring(duration: 0.22), value: session.tray)
    }
    /// Tava: alegi unealta, apoi treci cu degetul peste câmp.
    private var trayBar: some View {
        let thing: Thing? = { if case .thing(let id)? = session.picked { return session.farm.thing(id) }; return nil }()
        return ScrollView(.horizontal) { HStack(spacing: 6) {
            ForEach(session.tray, id: \.self) { t in let id = t.icon(session.farm, on: thing), n = count(t, id)
                Knob(on: session.held == t, name: Content.shared.name(id)) { choose(t) } label: { Pic(id: id, side: 30).opacity(n == 0 ? 0.45 : 1).overlay(alignment: .bottomTrailing) { if let n { Ink("\(n)", 12).offset(x: 8, y: 6) } } } }
            Knob(name: "Închide") { session.dismiss() } label: { Image(systemName: "xmark").font(.system(size: 15, weight: .heavy)).foregroundStyle(Paint.ink) }
        }.padding(.horizontal, 14).padding(.vertical, 6) }.scrollIndicators(.hidden)
    }
    private func count(_ t: Tool, _ id: String) -> Int? { switch t { case .sickle, .basket: return nil; default: return session.farm.count(id) } }
    private func choose(_ t: Tool) {
        if case .seed(let c) = t, session.farm.count(c) == 0 { guard session.act(.buySeed(c)) else { return } }
        session.held = session.held == t ? nil : t; session.buzz(.click)
    }
}
