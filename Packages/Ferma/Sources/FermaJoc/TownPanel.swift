import FarmCore
import SwiftUI

/// Satul: hartă pe care o tragi cu degetul, cu gara, trenul, prăvăliile și oaspeții care așteaptă.
struct TownPanel: View {
    let session: Session
    @State private var at = CGSize(width: 20, height: -30); @State private var drag = CGSize.zero; @State private var shop: String?; @State private var image: UIImage?
    private static let k = 0.36   // puncte de ecran pe pixel de hartă
    private static let places: [(String, Double, Double)] = [("bacanie", 3.6, 5.0), ("ceainarie", 9.6, 4.4), ("pensiune", 4.6, 9.4), ("teatru", 9.8, 8.2)]
    private func spot(_ a: Double, _ b: Double) -> CGPoint { CGPoint(x: (a - b) * 64 * Self.k, y: ((a + b) * 41 - 512) * Self.k) }
    var body: some View {
        let f = session.farm, t = f.town
        ZStack(alignment: .top) {
            Color(red: 0.62, green: 0.78, blue: 0.22)
            GeometryReader { g in ZStack { TimelineView(.periodic(from: .now, by: 1)) { c in map(f, c.date.timeIntervalSince1970) } }.frame(width: g.size.width, height: g.size.height).offset(x: at.width + drag.width, y: at.height + drag.height) }
                .contentShape(Rectangle()).gesture(DragGesture(minimumDistance: 8).onChanged { drag = $0.translation }.onEnded { v in at = CGSize(width: min(110, max(-110, at.width + v.translation.width)), height: min(90, max(-90, at.height + v.translation.height))); drag = .zero })
            HStack { Knob("ui_x", "Închide", .rosu, side: 38) { session.close() }; Ink(t.repaired ? "Satul, nivel \(t.level)" : "Gara veche", 14); Spacer() }.padding(.leading, 14).padding(.top, 8)
            VStack { Spacer(); TimelineView(.periodic(from: .now, by: 1)) { c in footer(f, c.date.timeIntervalSince1970) }.padding(.horizontal, 12).padding(.bottom, 14) }
            if let shop { ShopSheet(session: session, id: shop) { self.shop = nil } }
        }.ignoresSafeArea().onAppear { image = AtlasTable.image("oras", "jpg") }.onDisappear { image = nil }.accessibilityIdentifier("meniu")
    }
    @ViewBuilder private func map(_ f: Farm, _ now: Double) -> some View {
        let t = f.town
        if let image { Image(uiImage: image).resizable().frame(width: 1024 * Self.k, height: 1024 * Self.k) }
        Pic(t.repaired ? "gara" : "gara_inchisa", 104).position(spot(1.2, 3.4)).offset(x: 104, y: 98)
        if t.repaired, t.trainAt - now > 10500 || !t.guests.isEmpty { Pic("tren", 84).position(spot(1.6, 7.4)).offset(x: 104, y: 112) }
        ForEach(Self.places, id: \.0) { p in let open = t.services.contains(p.0), wait = t.guests.filter { $0.service == p.0 }
            Button { if t.repaired { shop = p.0; session.buzz(.click) } else { session.say("Repară întâi gara") } } label: { VStack(spacing: -10) { if let g = wait.first(where: { $0.end.map { $0 <= now } ?? false }) ?? wait.first { ZStack { Pic("fx_balon", 40); Pic(g.end == nil ? g.needs.keys.first ?? "" : g.end! <= now ? "ui_moneda" : "ui_ceas", 22).offset(y: -4) } } else { Color.clear.frame(width: 40, height: 40) }; Pic("t_" + p.0, 96).saturation(open ? 1 : 0.15).overlay { if !open { Pic("ui_lacat", 30) } } }.contentShape(Rectangle()) }.buttonStyle(Squash()).accessibilityLabel(Content.shared.town.services.first { $0.id == p.0 }?.name ?? "").position(spot(p.1, p.2)).offset(x: 104, y: 84) }
        ForEach(Array(t.guests.enumerated().filter { $0.element.end == nil }.prefix(6)), id: \.offset) { k, g in Pic("om_" + g.person, 34).position(spot(6.0 + Double(k % 3) * 0.9, 6.0 + Double(k / 3) * 1.0)).offset(x: 104, y: 112).allowsHitTesting(false) }
    }
    @ViewBuilder private func footer(_ f: Farm, _ now: Double) -> some View {
        let t = f.town
        if let e = t.repairEnd { Bar(part: 1 - (e - now) / 43200, text: "Reparații: \(span(e - now))") }
        else if !t.repaired { Plank("Repară gara", icon: "ui_moneda", amount: "12000", f.coins >= 12000 ? .verde : .gri) { session.act(.repairStation) } }
        else if t.services.isEmpty { Ink("Deschide o prăvălie", 13) } else { Ink("Trenul vine în \(span(max(0, t.trainAt - now)))", 12) }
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
