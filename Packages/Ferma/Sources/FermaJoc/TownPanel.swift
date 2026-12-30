import FarmCore
import SwiftUI

/// Satul: hartă pe care o tragi cu degetul, cu gara, trenul, prăvăliile și oaspeții care așteaptă.
struct TownPanel: View {
    let session: Session
    @State private var at = CGSize(width: 16, height: 34); @State private var drag = CGSize.zero; @State private var shop: String?; @State private var image: UIImage?
    private static let k: CGFloat = 0.42   // puncte de ecran pe pixel de hartă
    /// Unde stă fiecare prăvălie, în pătrățele de hartă, din spate în față.
    private static let places: [(String, Double, Double)] = [("ceainarie", 9.6, 4.4), ("pensiune", 4.6, 9.4), ("teatru", 9.8, 8.2), ("bacanie", 8.0, 11.4)]
    private func spot(_ a: Double, _ b: Double) -> CGPoint { CGPoint(x: ((a - b) * 64 + 512) * Double(Self.k), y: (a + b) * 41 * Double(Self.k)) }
    var body: some View {
        let f = session.farm, t = f.town
        ZStack(alignment: .top) {
            Color(red: 0.62, green: 0.78, blue: 0.22)
            GeometryReader { g in ZStack { TimelineView(.periodic(from: .now, by: 1)) { c in map(f, c.date.timeIntervalSince1970) } }.frame(width: g.size.width, height: g.size.height).offset(x: at.width + drag.width, y: at.height + drag.height) }
                .contentShape(Rectangle()).gesture(DragGesture(minimumDistance: 8).onChanged { drag = $0.translation }.onEnded { v in at = CGSize(width: min(110, max(-110, at.width + v.translation.width)), height: min(90, max(-90, at.height + v.translation.height))); drag = .zero })
            Headline(t.repaired ? "Satul, nivel \(t.level)" : "Gara veche").allowsHitTesting(false)
            VStack { Spacer(); TimelineView(.periodic(from: .now, by: 1)) { c in footer(f, c.date.timeIntervalSince1970) }.frame(maxWidth: .infinity).padding(.leading, 62).padding(.trailing, 10).padding(.bottom, 14) }
            VStack { Spacer(); HStack { Shut { session.close() }; Spacer() } }
            if let shop { ShopSheet(session: session, id: shop) { self.shop = nil } }
        }.ignoresSafeArea().onAppear { image = AtlasTable.image("oras", "jpg") }.onDisappear { image = nil }.accessibilityIdentifier("meniu")
    }
    private func map(_ f: Farm, _ now: Double) -> some View {
        let t = f.town, side = 1024 * Self.k
        return ZStack {
            if let image { Image(uiImage: image).resizable().frame(width: side, height: side) }
            if t.repaired, t.trainAt - now > 10500 || !t.guests.isEmpty { Stand("tren", Self.k, spot(1.6, 5.6)) }
            Stand(t.repaired ? "gara" : "gara_inchisa", Self.k, spot(3.6, 5.0))
            ForEach(Array(t.guests.enumerated().filter { $0.element.end == nil }.prefix(6)), id: \.offset) { k, g in Stand("om_" + g.person, Self.k, spot(5.8 + Double(k % 3) * 0.9, 5.6 + Double(k / 3) * 1.1)) }
            ForEach(Self.places, id: \.0) { p in house(p.0, spot(p.1, p.2), t, now) }
        }.frame(width: side, height: side)
    }
    private func house(_ id: String, _ q: CGPoint, _ t: Town, _ now: Double) -> some View {
        let open = t.services.contains(id), wait = t.guests.filter { $0.service == id }, g = wait.first { $0.end.map { $0 <= now } ?? false } ?? wait.first
        return ZStack {
            Stand("t_" + id, Self.k, q).saturation(open ? 1 : 0.2)
            if !open { Pic("ui_lacat", 30).position(q) }
            if let g { ZStack { Pic("fx_balon", 40); Pic(g.end.map { $0 <= now ? "ui_moneda" : "ui_ceas" } ?? g.needs.keys.sorted().first ?? "", 22).offset(y: -4) }.position(x: q.x, y: q.y - 66) }
            Button { if t.repaired { shop = id; session.buzz(.click) } else { session.say("Repară întâi gara") } } label: { Color.clear.frame(width: 96, height: 78).contentShape(Rectangle()) }
                .buttonStyle(.plain).accessibilityLabel(Content.shared.town.services.first { $0.id == id }?.name ?? "").position(x: q.x, y: q.y - 14)
        }
    }
    @ViewBuilder private func footer(_ f: Farm, _ now: Double) -> some View {
        let t = f.town
        if let e = t.repairEnd { Bar(part: 1 - (e - now) / 43200, text: "Reparații: \(span(e - now))") }
        else if !t.repaired { Plank("Repară gara", icon: "ui_moneda", amount: "12000", f.coins >= 12000 ? .verde : .gri) { session.act(.repairStation) } }
        else if t.services.isEmpty { Ink("Deschide o prăvălie", 13) } else { Ink("Trenul vine în \(span(max(0, t.trainAt - now)))", 12) }
    }
}
/// Un desen așezat cu piciorul exact în punctul dat, la scara hărții.
private struct Stand: View {
    let id: String, k: CGFloat, foot: CGPoint; @Environment(\.icons) private var icons
    init(_ id: String, _ k: CGFloat, _ foot: CGPoint) { self.id = id; self.k = k; self.foot = foot }
    var body: some View {
        if let i = icons?[id], let r = icons?.shape(id) { Image(uiImage: i).resizable().frame(width: r.w * k, height: r.h * k).position(x: foot.x + (r.w / 2 - r.ax) * k, y: foot.y + (r.h / 2 - r.ay) * k).allowsHitTesting(false).accessibilityHidden(true) }
    }
}
private struct ShopSheet: View {
    let session: Session, id: String, close: () -> Void
    var body: some View {
        let f = session.farm, s = Content.shared.town.services.first { $0.id == id }!, open = f.town.services.contains(id)
        Board(title: s.name, close: close) { now in
            if !open { Card { VStack(spacing: 6) { Pic("t_" + id, 96); if f.level < s.level { HStack { Pic("ui_lacat", 20); Note("De la nivelul \(s.level)", 13) } }; Plank("Deschide", icon: "ui_moneda", amount: short(s.coins), f.level >= s.level && f.coins >= s.coins ? .verde : .gri) { if session.act(.openService(id)) { session.sound.play("construieste"); session.buzz(.success, true) } } } } }
            else {
                let mine = f.town.guests.indices.filter { f.town.guests[$0].service == id }
                if mine.isEmpty { Card { VStack { Pic("ui_tren", 50); Note("Oaspeții vin cu trenul", 13) } } }
                ForEach(mine, id: \.self) { k in let g = f.town.guests[k]; Card { HStack { Pic("fata_" + g.person, 40); VStack(alignment: .leading, spacing: 2) { Note(Content.shared.town.people.first { $0.id == g.person }?.name ?? "", 12)
                    if let e = g.end { if e > now { Bar(part: 1 - (e - now) / s.seconds, text: span(e - now)) } else { Plank("Condu la tren", .galben) { if session.act(.farewell(k)) { session.buzz(.success, true) } } } } else { HStack { Needs(farm: f, needs: g.needs); Plank("Dă", f.has(g.needs) ? .verde : .gri) { if session.act(.welcome(k)) { session.sound.play("aduna") } } } } }; Spacer(minLength: 0) } } }
            }
        }
    }
}
