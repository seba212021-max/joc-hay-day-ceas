import FarmCore
import SwiftUI

/// Alege meniul de arătat peste fermă.
struct PanelView: View {
    let session: Session, panel: Panel, onExit: (() -> Void)?, onTest: () -> Void
    var body: some View {
        Group { switch panel {
        case .menu: MenuPanel(session: session, onExit: onExit)
        case .orders: OrdersPanel(session: session)
        case .stall: StallPanel(session: session)
        case .news: NewsPanel(session: session)
        case .boat: BoatPanel(session: session)
        case .fish: FishPanel(session: session)
        case .mine: MinePanel(session: session)
        case .town: TownPanel(session: session)
        case .visitors: VisitorsPanel(session: session)
        case .pets: PetsPanel(session: session)
        case .helper: HelperPanel(session: session)
        case .wheel: WheelPanel(session: session)
        case .contest: ContestPanel(session: session)
        case .awards: AwardsPanel(session: session)
        case .settings: SettingsPanel(session: session)
        case .diagnostics: DiagnosticsPanel(session: session, onTest: onTest)
        case .shop: ShopPanel(session: session)
        case .barn: StorePanel(session: session, silo: false)
        case .silo: StorePanel(session: session, silo: true)
        case .level(let n): LevelPanel(session: session, level: n)
        case .building(let id): BuildingPanel(session: session, id: id)
        case .growing(let id): GrowingPanel(session: session, id: id)
        case .pen(let id): PenPanel(session: session, id: id)
        case .decor(let id): DecorPanel(session: session, id: id)
        case .zone(let id): ZonePanel(session: session, id: id)
        case .prize(let i, let n): PrizePanel(session: session, item: i, n: n)
        case .report(let t): Board(title: "Rezultat", close: session.close) { _ in Card { Note(t, 14).multilineTextAlignment(.center) } }
        } }.id(panel)
    }
}

private struct MenuPanel: View {
    let session: Session, onExit: (() -> Void)?
    private static let list: [(String, String, Panel, String)] = [("ui_ciocan", "Magazin", .shop, ""), ("ui_hambar", "Hambar", .barn, ""), ("ui_siloz", "Siloz", .silo, ""), ("ui_camion", "Comenzi", .orders, "camion"), ("ui_taraba", "Tarabă", .stall, "taraba"), ("ui_ziar", "Ziar", .news, "ziar"), ("ui_om", "Vizitatori", .visitors, "vizitatori"), ("ui_roata", "Roată", .wheel, "roata"), ("ui_trofeu", "Realizări", .awards, "realizari"), ("ui_laba", "Prieteni", .pets, "prietenos"), ("ui_mana", "Ajutor", .helper, "ajutor"), ("ui_barca", "Barcă", .boat, "barca"), ("ui_stea", "Întrecere", .contest, "intrecere"), ("ui_mina", "Mină", .mine, "mina"), ("ui_undita", "Pescuit", .fish, "pescuit"), ("ui_tren", "Sat", .town, "oras"), ("ui_setari", "Setări", .settings, "")]
    var body: some View {
        Board(title: "Ferma mea", close: session.close) { _ in
            HStack(spacing: 10) { ForEach([("ui_moneda", session.farm.coins), ("ui_diamant", session.farm.gems), ("ui_cupon", session.farm.coupons)], id: \.0) { p in HStack(spacing: 2) { Pic(p.0, 20); Ink(short(p.1), 13) } } }
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 2), count: 3), spacing: 6) {
                ForEach(Self.list, id: \.1) { r in let ok = r.3.isEmpty || session.farm.unlocked(r.3)
                    VStack(spacing: 0) { Knob(r.0, r.1, ok ? .crem : .gri, side: 48, badge: ok ? nil : "niv \(Content.shared.feature(r.3))", faded: !ok) { session.open(r.2) }; Ink(r.1, 11).lineLimit(1).minimumScaleFactor(0.7).accessibilityHidden(true) } }
                if let onExit { VStack(spacing: 0) { Knob("ui_inapoi", "Ieși din joc", .rosu, side: 48, action: onExit); Ink("Ieșire", 11).accessibilityHidden(true) } }
            }
        }
    }
}

// MARK: producție, câmp, țarc

private struct BuildingPanel: View {
    let session: Session, id: Int
    var body: some View {
        let f = session.farm, e = session.engine, c = Content.shared, t = f.thing(id), ref = t?.ref ?? ""
        Board(title: c.name(ref), close: session.close) { now in
            if let t {
                if t.end > now {
                    Card { VStack(spacing: 6) { Pic("c_schela", 70); Bar(part: 1 - (t.end - now) / max(1, t.end - t.start), text: span(t.end - now)); Plank("Termină", icon: "ui_diamant", amount: "\(e.gemCost(t.end - now))", .albastru) { if session.act(.speedBuild(id)) { session.close() } } } }
                } else {
                    Card { VStack(spacing: 5) {
                        HStack(spacing: 0) { ForEach(0..<3, id: \.self) { k in Pic("ui_stea", 16).opacity(f.stars(ref) > k ? 1 : 0.22) }; Spacer(); Note("\(t.queue.count)/\(t.slots) locuri", 12) }
                        HStack(spacing: 4) { ForEach(0..<min(5, t.slots), id: \.self) { k in ZStack { RoundedRectangle(cornerRadius: 9).fill(Paint.sand); RoundedRectangle(cornerRadius: 9).strokeBorder(Paint.wood, lineWidth: 1.5); if t.queue.indices.contains(k) { Pic(t.queue[k].item, 28).opacity(k == 0 ? 1 : 0.6) } }.frame(width: 32, height: 34) } }
                        if let j = t.queue.first { Bar(part: 1 - (j.end - now) / max(1, j.end - j.start), text: span(j.end - now)); Plank("Grăbește", icon: "ui_diamant", amount: "\(e.gemCost(j.end - now))", .albastru) { session.act(.speedJob(id)) } }
                        if !t.ready.isEmpty { Plank("Strânge \(t.ready.count)", .galben) { session.takeAll(id) } }
                    } }
                    ForEach(c.recipeList.filter { $0.building == ref }, id: \.item) { r in let open = r.level <= f.level, ok = open && f.has(r.needs)
                        Button { if session.act(.enqueue(id, r.item)) { session.buzz(.click); session.sound.play("foc", 0.5) } } label: { Card { HStack(spacing: 6) {
                            Pic(r.item, 40).opacity(open ? 1 : 0.4)
                            VStack(alignment: .leading, spacing: 1) { Note(c.name(r.item), 13); if open { HStack(spacing: 2) { Pic("ui_ceas", 13); Note(span(e.duration(r)), 11) }; Needs(farm: f, needs: r.needs) } else { HStack(spacing: 3) { Pic("ui_lacat", 16); Note("Nivelul \(r.level)", 12) } } }
                            Spacer(minLength: 0); Note("\(f.count(r.item))", 12) } }.overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(ok ? Paint.leaf : .clear, lineWidth: 3)) }.buttonStyle(Squash()).accessibilityLabel("Produ \(c.name(r.item))") }
                    if let b = c.buildings[ref], t.slots < b.maxSlots { Plank("Loc nou", icon: "ui_diamant", amount: "\(e.slotCost(t))", .albastru) { session.act(.addSlot(id)) } }
                    if f.unlocked("editare") { Plank("Mută", .crem) { session.close(); session.lift(id) } }
                }
            }
        }
    }
}
private struct GrowingPanel: View {
    let session: Session, id: Int
    var body: some View {
        let t = session.farm.thing(id), c = Content.shared, name = t.map { $0.crop ?? $0.ref } ?? ""
        Board(title: c.name(name), close: session.close) { now in
            if let t { Card { VStack(spacing: 7) {
                HStack { Pic(t.crop ?? c.trees[t.ref]?.item ?? "", 54); if t.kind == "pom" { VStack(alignment: .leading) { Note("Recolte rămase", 12); Ink("\(t.left)", 18) } } }
                if t.end > now { Bar(part: 1 - (t.end - now) / max(1, t.end - t.start), text: span(t.end - now)); Plank("Grăbește", icon: "ui_diamant", amount: "\(session.engine.gemCost(t.end - now))", .albastru) { if session.act(.speedField(id)) { session.close() } } } else { Note("Este gata de cules!", 14) }
                if session.farm.unlocked("editare") { Plank("Mută", .crem) { session.close(); session.lift(id) } }
            } } }
        }
    }
}
private struct PenPanel: View {
    let session: Session, id: Int
    var body: some View {
        let f = session.farm, c = Content.shared, t = f.thing(id), k = t.flatMap { c.animals[$0.ref] }
        Board(title: k?.name ?? "", close: session.close) { now in
            if let t, let k {
                Card { HStack { Pic(t.ref, 60); VStack(alignment: .leading, spacing: 3) { Note("\(t.animals.count) din \(k.capacity)", 14); HStack(spacing: 3) { Note("Dă", 12); Pic(k.product, 24) }; HStack(spacing: 3) { Note("Vrea", 12); Need(id: k.feed, have: f.count(k.feed), want: 1) } }; Spacer(minLength: 0) } }
                ForEach(t.animals.indices, id: \.self) { n in let a = t.animals[n]; if let e = a.end, e > now { Card { VStack(spacing: 3) { Bar(part: 1 - (e - now) / max(1, e - a.start), text: span(e - now)); Plank("Grăbește", icon: "ui_diamant", amount: "\(session.engine.gemCost(e - now))", .albastru) { session.act(.speedAnimal(id, n)) } } } } }
                if t.animals.count < k.capacity { Plank("Încă un animal", icon: "ui_moneda", amount: short(k.cost), f.coins >= k.cost ? .verde : .gri) { if session.act(.buyAnimal(id)) { session.sound.play(t.ref) } } }
                if f.unlocked("editare") { Plank("Mută țarcul", .crem) { session.close(); session.lift(id) } }
            }
        }
    }
}
private struct DecorPanel: View {
    let session: Session, id: Int
    var body: some View {
        let t = session.farm.thing(id), d = t.flatMap { Content.shared.decor[$0.ref] }
        Board(title: d?.name ?? "", close: session.close) { _ in Card { VStack(spacing: 6) { Pic(d?.id ?? "", 80); Plank("Mută", .verde) { session.close(); session.lift(id) }; if let d { Plank("Vinde", icon: d.coupons > 0 ? "ui_cupon" : "ui_moneda", amount: "\(d.coupons > 0 ? d.coupons / 2 : d.coins / 2)", .rosu) { if session.act(.sellThing(id)) { session.close() } } } } } }
    }
}

// MARK: hambar, siloz, magazin

private struct StorePanel: View {
    let session: Session, silo: Bool; @State private var pick: String?
    var body: some View {
        let f = session.farm, c = Content.shared, used = silo ? f.siloUsed : f.barnUsed, cap = silo ? f.siloCap : f.barnCap, up = silo ? f.siloUp : f.barnUp, mats = silo ? c.rules.siloMaterials : c.rules.barnMaterials
        Board(title: silo ? "Siloz" : "Hambar", close: session.close) { _ in
            Bar(part: Double(used) / Double(max(1, cap)), text: "\(used) / \(cap)")
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 4), count: 4), spacing: 4) {
                ForEach(c.itemList.filter { f.count($0.id) > 0 && $0.inSilo == silo }) { i in Button { pick = pick == i.id ? nil : i.id; session.buzz(.click) } label: { ZStack(alignment: .bottomTrailing) { RoundedRectangle(cornerRadius: 10).fill(pick == i.id ? Paint.gold : Paint.cream); Pic(i.id, 34).frame(maxWidth: .infinity, maxHeight: .infinity); Ink("\(f.count(i.id))", 12).padding(2) }.frame(height: 42).overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(Paint.wood, lineWidth: 1.4)) }.buttonStyle(Squash()).accessibilityLabel("\(i.name) \(f.count(i.id))") }
            }
            if let p = pick, f.count(p) > 0 { Card { VStack(spacing: 4) { Note(c.name(p), 14); HStack(spacing: 6) { ForEach([1, 5], id: \.self) { n in if f.count(p) >= n { Plank("\(n)×", icon: "ui_moneda", amount: "\(max(1, Int(Double(c.price(p) * n) * 0.7)))", .rosu) { session.act(.quickSell(p, n)) } } } }; Note("Vânzare rapidă, preț mic", 11) } } }
            Card { VStack(spacing: 4) { Note("Mărește cu \(c.rules.storageStep) locuri", 13); Needs(farm: f, needs: Dictionary(uniqueKeysWithValues: mats.map { ($0, up + 1) })); Plank("Mărește", mats.allSatisfy { f.count($0) > up } ? .verde : .gri) { if session.act(silo ? .upgradeSilo : .upgradeBarn) { session.sound.play("construieste"); session.buzz(.success, true) } } } }
        }
    }
}
private struct ShopPanel: View {
    let session: Session; @State private var tab = 0
    var body: some View {
        let c = Content.shared
        Board(title: "Magazin", close: session.close) { _ in
            HStack(spacing: -3) { ForEach(Array(zip(0..., [("sol", "ou", "Câmp și țarcuri"), ("", "ui_hambar", "Clădiri"), ("", "mar", "Pomi"), ("", "d_flori", "Decor"), ("", "topor", "Unelte")])), id: \.0) { k, t in Knob(t.1, t.2, tab == k ? .galben : .crem, side: 36) { tab = k; session.buzz(.click) } } }
            switch tab {
            case 0: row("camp", "", "Brazdă nouă", 1, "grau"); ForEach(c.animalList, id: \.id) { row("tarc", $0.id, "Țarc: " + $0.name.lowercased(), $0.level, $0.id) }
            case 1: ForEach(c.buildingList, id: \.id) { row("cladire", $0.id, $0.name, $0.level, "c_" + $0.id) }
            case 2: ForEach(c.treeList, id: \.id) { row("pom", $0.id, $0.name, $0.level, $0.item) }
            case 3: ForEach(c.decorList, id: \.id) { row("decor", $0.id, $0.name, $0.level, $0.id) }
            default: ForEach(["topor", "ferastrau", "tarnacop", "galeata", "lopata", "dinamita", "butoi"], id: \.self) { t in Card { HStack { Pic(t, 38); VStack(alignment: .leading) { Note(c.name(t), 13); Note("Ai \(session.farm.count(t))", 11) }; Spacer(minLength: 0); Plank("", icon: "ui_moneda", amount: short(session.engine.toolPrice(t)), session.farm.coins >= session.engine.toolPrice(t) ? .verde : .gri) { if session.act(.buyTool(t)) { session.sound.play("moneda") } } } } }
            }
        }
    }
    private func row(_ kind: String, _ ref: String, _ name: String, _ level: Int, _ pic: String) -> some View {
        let f = session.farm, e = session.engine, n = e.count(kind, ref), top = e.limit(kind, ref), open = f.level >= level, coupons = kind == "decor" ? Content.shared.decor[ref]?.coupons ?? 0 : 0, price = coupons > 0 ? coupons : e.cost(kind, ref), rich = coupons > 0 ? f.coupons >= price : f.coins >= price
        return Card { HStack(spacing: 5) { Pic(pic, 44).opacity(open ? 1 : 0.45); VStack(alignment: .leading, spacing: 1) { Note(name, 13).lineLimit(2).minimumScaleFactor(0.75); if open && kind != "decor" { Note("\(n) din \(top)", 11) } }; Spacer(minLength: 0)
            if !open { VStack(spacing: 0) { Pic("ui_lacat", 20); Note("niv \(level)", 11) } } else if n >= top { Pic("ui_bifa", 26) } else { Plank("", icon: coupons > 0 ? "ui_cupon" : "ui_moneda", amount: price == 0 ? "gratis" : short(price), rich ? .verde : .gri) { if rich { session.plan(kind, ref) } else { session.say((coupons > 0 ? Refusal.coupons(price - f.coupons) : .coins(price - f.coins)).text); session.buzz(.failure, true) } } } } }
            .accessibilityElement(children: .contain).accessibilityLabel(name)
    }
}

// MARK: comerț

private struct OrdersPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm
        Board(title: "Comenzi", close: session.close) { now in
            if let t = f.truck { Card { VStack(spacing: 4) { Pic("camion", 60); Bar(part: 1 - (t.end - now) / 12, text: "Se întoarce în \(span(t.end - now))") } } }
            ForEach(f.orders, id: \.id) { o in
                Card { if o.readyAt > now { HStack { Pic("ui_ceas", 26); Note("Comandă nouă în \(span(o.readyAt - now))", 12); Spacer(minLength: 0) } } else { VStack(spacing: 4) {
                    HStack(spacing: 4) { Pic("fata_" + o.person, 34); Needs(farm: f, needs: o.needs); Spacer(minLength: 0) }
                    HStack(spacing: 4) { VStack(alignment: .leading, spacing: 0) { HStack(spacing: 2) { Pic("ui_moneda", 15); Note(short(o.coins), 12) }; HStack(spacing: 2) { Pic("ui_stea", 15); Note("\(o.xp)", 12) } }; Spacer(minLength: 0)
                        Knob("ui_x", "Refuză comanda", .rosu, side: 34) { session.act(.discard(o.id)) }
                        Plank("Trimite", f.has(o.needs) && f.truck == nil ? .verde : .gri) { if session.act(.deliver(o.id)) { session.buzz(.success, true); session.close(); session.onFocus?(.truck) } } } } } }
            }
        }
    }
}
private struct StallPanel: View {
    let session: Session; @State private var slot: Int?; @State private var item: String?; @State private var n = 1; @State private var price = 1
    var body: some View {
        let f = session.farm, c = Content.shared
        Board(title: "Taraba", close: session.close) { now in
            if let slot, f.stall.indices.contains(slot), f.stall[slot] == nil {
                if let item, f.count(item) > 0 { Card { VStack(spacing: 4) {
                    HStack { Pic(item, 40); VStack(alignment: .leading) { Note(c.name(item), 13); Note("Ai \(f.count(item))", 11) }; Spacer(minLength: 0) }
                    stepper("\(n) buc.", { set(item, n - 1) }, { set(item, n + 1) })
                    stepper("\(price)", icon: "ui_moneda", { price = max(1, price - stepSize(item)) }, { price = min(c.topPrice(item, n), price + stepSize(item)) })
                    Note("Se vinde în circa \(span(session.engine.sellTime(item, n, price)))", 11)
                    HStack { Knob("ui_inapoi", "Alt produs", side: 38) { self.item = nil }; Plank("Pune la vânzare", .verde) { if session.act(.post(slot, item, n, price)) { self.slot = nil; self.item = nil; session.sound.play("aduna") } } }
                } } } else {
                    Note("Ce vinzi?", 14)
                    LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 4), count: 4), spacing: 4) { ForEach(c.itemList.filter { f.count($0.id) > 0 }) { i in Button { item = i.id; set(i.id, min(5, f.count(i.id))); session.buzz(.click) } label: { ZStack(alignment: .bottomTrailing) { RoundedRectangle(cornerRadius: 10).fill(Paint.cream); Pic(i.id, 32).frame(maxWidth: .infinity, maxHeight: .infinity); Ink("\(f.count(i.id))", 11).padding(2) }.frame(height: 42) }.buttonStyle(Squash()).accessibilityLabel(i.name) } }
                    Knob("ui_inapoi", "Înapoi la tarabă", side: 40) { self.slot = nil }
                }
            } else {
                LazyVGrid(columns: [GridItem(.flexible(), spacing: 6), GridItem(.flexible())], spacing: 6) { ForEach(f.stall.indices, id: \.self) { k in Card { cell(k, f.stall[k], now) }.frame(minHeight: 84) } }
                if f.stall.count < 12 { Plank("Loc nou", icon: "ui_moneda", amount: short(session.engine.stallSlotCost), f.coins >= session.engine.stallSlotCost ? .galben : .gri) { session.act(.addStallSlot) } }
            }
        }
    }
    @ViewBuilder private func cell(_ k: Int, _ l: Listing?, _ now: Double) -> some View {
        if let l { if l.sold { Button { session.act(.cash(k)) } label: { VStack(spacing: 1) { Pic("ui_moneda", 34); Ink("+\(short(l.price))", 14); Note("Vândut!", 11) }.frame(maxWidth: .infinity) }.buttonStyle(Squash()).accessibilityLabel("Ia \(l.price) monede") }
            else { VStack(spacing: 1) { HStack(spacing: 1) { Pic(l.item, 26); Note("×\(l.count)", 12) }; HStack(spacing: 1) { Pic("ui_moneda", 13); Note(short(l.price), 11) }; HStack(spacing: 0) { if l.ad { Pic("ui_ziar", 24).frame(width: 40, height: 40) } else { Knob("ui_ziar", "Pune anunț", now >= session.farm.adAt ? .galben : .gri, side: 32) { if session.act(.advertise(k)) { session.say("Anunțul e în ziar") } } }; Knob("ui_x", "Retrage", .rosu, side: 32) { session.act(.withdraw(k)) } } } } }
        else { Button { slot = k; item = nil; session.buzz(.click) } label: { VStack(spacing: 2) { Pic("ui_plus", 32); Note("Loc liber", 11) }.frame(maxWidth: .infinity, minHeight: 68).contentShape(Rectangle()) }.buttonStyle(Squash()).accessibilityLabel("Loc liber \(k + 1)") }
    }
    private func stepSize(_ i: String) -> Int { max(1, Content.shared.topPrice(i, n) / 12) }
    private func set(_ i: String, _ k: Int) { let q = Double(price) / Double(max(1, Content.shared.topPrice(i, n))), fresh = price <= 1; n = min(10, max(1, min(k, session.farm.count(i)))); price = max(1, Int(Double(Content.shared.topPrice(i, n)) * (fresh ? 0.6 : q))) }
    private func stepper(_ t: String, icon: String? = nil, _ less: @escaping () -> Void, _ more: @escaping () -> Void) -> some View { HStack { Knob("ui_minus", "Mai puțin", side: 38) { less(); session.buzz(.click) }; Spacer(); if let icon { Pic(icon, 18) }; Ink(t, 15); Spacer(); Knob("ui_plus", "Mai mult", side: 38) { more(); session.buzz(.click) } } }
}
private struct NewsPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm
        Board(title: "Foaia Satului", close: session.close) { now in
            Ink("Ediție nouă în \(span(max(0, f.newsAt + Content.shared.rules.newspaperSeconds - now)))", 11)
            ForEach(f.news.indices, id: \.self) { k in let o = f.news[k]; Card { HStack(spacing: 5) { Pic(o.item, 38); VStack(alignment: .leading, spacing: 0) { Note("\(o.count) × \(Content.shared.name(o.item))", 12); Note(o.seller, 10, Paint.bark) }; Spacer(minLength: 0); if o.bought { Pic("ui_bifa", 26) } else { Plank("", icon: "ui_moneda", amount: short(o.price), f.coins >= o.price ? .verde : .gri) { if session.act(.buyOffer(k)) { session.sound.play("aduna"); session.buzz(.click) } } } } } }
        }
    }
}
private struct VisitorsPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm, c = Content.shared
        Board(title: "Vizitatori", close: session.close) { _ in
            if f.visitors.isEmpty { Card { VStack { Pic("ui_om", 50); Note("Nimeni la poartă acum", 13) } } }
            ForEach(f.visitors.indices, id: \.self) { k in let v = f.visitors[k]; Card { VStack(spacing: 4) {
                HStack { Pic("fata_" + v.person, 44); VStack(alignment: .leading, spacing: 1) { Note(c.town.people.first { $0.id == v.person }?.name ?? "", 12); Need(id: v.item, have: f.count(v.item), want: v.count); HStack(spacing: 2) { Pic("ui_moneda", 15); Note(short(v.coins), 12); Pic("ui_stea", 15); Note("\(v.xp)", 12) } }; Spacer(minLength: 0) }
                HStack { Plank("Nu acum", .rosu) { session.act(.refuse(k)) }; Plank("Vinde", f.count(v.item) >= v.count ? .verde : .gri) { if session.act(.serve(k)) { session.buzz(.success, true) } } } } } }
        }
    }
}
private struct BoatPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm, b = f.boat
        Board(title: "Barca", close: session.close) { now in
            if !b.repaired {
                Card { VStack(spacing: 6) { Pic("barca_rupta", 84); if let e = b.repairEnd { Bar(part: 1 - (e - now) / 21600, text: span(e - now)) } else { Note("Barca are scânduri rupte", 12); Plank("Repară", icon: "ui_moneda", amount: "3500", f.coins >= 3500 ? .verde : .gri) { session.act(.repairBoat) } } } }
            } else if b.crates.isEmpty { Card { VStack(spacing: 6) { Pic("ponton", 80); Note("Se întoarce în \(span(max(0, b.backAt - now)))", 13) } } }
            else {
                Ink("Pleacă în \(span(b.leaveAt - now))", 12)
                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 5), count: 3), spacing: 5) { ForEach(b.crates.indices, id: \.self) { k in let q = b.crates[k]
                    Button { if !q.filled, session.act(.fillCrate(k)) { session.sound.play("aduna"); session.buzz(.click) } } label: { VStack(spacing: 0) { Pic(q.filled ? "ui_bifa" : q.item, 32); if !q.filled { Note("\(f.count(q.item))/\(q.count)", 11, f.count(q.item) >= q.count ? Color(red: 0.25, green: 0.5, blue: 0.1) : Paint.berry) } }.frame(maxWidth: .infinity, minHeight: 52).background(RoundedRectangle(cornerRadius: 9).fill(q.filled ? Paint.leaf.opacity(0.55) : Paint.sand)).overlay(RoundedRectangle(cornerRadius: 9).strokeBorder(Paint.bark, lineWidth: 2)) }.buttonStyle(Squash()).accessibilityLabel("Ladă cu \(Content.shared.name(q.item))") } }
                Plank("Trimite barca", b.crates.allSatisfy(\.filled) ? .verde : .rosu) { if session.act(.sendBoat) { session.close() } }
            }
        }
    }
}
private struct HelperPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm, c = Content.shared, h = f.helper
        Board(title: "Miron ajută", close: session.close) { now in
            if let i = h.item { Card { VStack(spacing: 5) { HStack { Pic("fata_miron", 46); Pic(i, 40); Ink("×\(h.count)", 15) }; if h.backAt > now { Bar(part: 1 - (h.backAt - now) / 180, text: span(h.backAt - now)) } else { Note("Așteaptă loc în depozit", 12) } } } }
            else if h.restUntil > now { Card { VStack(spacing: 5) { Pic("fata_miron", 60); Note("Se odihnește \(span(h.restUntil - now))", 13) } } }
            else { Note("Ce să aducă?", 14); ForEach(c.itemList.filter { $0.level <= f.level && ["cultura", "produs", "animal", "fruct"].contains($0.kind) }) { i in let k = session.engine.helperCost(i.id); Card { HStack { Pic(i.id, 34); VStack(alignment: .leading) { Note(i.name, 12); Note("ai \(f.count(i.id)), aduce \(i.kind == "cultura" ? 5 : 2)", 10) }; Spacer(minLength: 0); Plank("", icon: "ui_moneda", amount: short(k), f.coins >= k ? .verde : .gri) { session.act(.hire(i.id)) } } } } }
        }
    }
}

// MARK: mină, pescuit, prieteni

private struct MinePanel: View {
    let session: Session; @State private var found: [(String, Int)] = []
    var body: some View {
        let f = session.farm, c = Content.shared
        Board(title: "Mina veche", close: session.close) { _ in
            Card { VStack(spacing: 4) { Pic("mina", 88); if !found.isEmpty { HStack(spacing: 8) { ForEach(found, id: \.0) { p in HStack(spacing: 1) { Pic(p.0, 28); Ink("+\(p.1)", 14) } } }.transition(.scale) } } }
            ForEach([("lopata", 2), ("dinamita", 3), ("butoi", 6)], id: \.0) { t in Card { HStack { Pic(t.0, 36); VStack(alignment: .leading) { Note(c.name(t.0), 13); Note("ai \(f.count(t.0)), scoate \(t.1)", 11) }; Spacer(minLength: 0)
                if f.count(t.0) > 0 { Plank("Sapă", .verde) { if let e = session.run(.mine(t.0)) { var s: [String: Int] = [:]; for case .got(let i, let n, _) in e { s[i, default: 0] += n }; withAnimation(.spring) { found = s.sorted { $0.key < $1.key }.map { ($0.key, $0.value) } }; session.sound.play(t.0 == "lopata" ? "taie" : "explozie"); session.buzz(.notification, true) } } } else { Plank("", icon: "ui_moneda", amount: short(session.engine.toolPrice(t.0)), f.coins >= session.engine.toolPrice(t.0) ? .galben : .gri) { session.act(.buyTool(t.0)) } } } } }
            HStack(spacing: 8) { ForEach(["min_argint", "min_aur", "min_platina"], id: \.self) { m in HStack(spacing: 1) { Pic(m, 26); Ink("\(f.count(m))", 13) } } }
        }
    }
}
/// Pescuit cu coroana: ții pluta peste pește până se umple bara.
private struct FishPanel: View {
    let session: Session
    @State private var crown = 0.5; @State private var start: Date?; @State private var inside = 0.0; @State private var last: Date?; @State private var seed = 0.0; @State private var result: Int?
    @FocusState private var focus: Bool
    private let length = 9.0
    private func fish(_ t: Double) -> Double { 0.5 + 0.30 * sin(t * 1.15 + seed) + 0.14 * sin(t * 2.6 + seed * 2) }
    var body: some View {
        let f = session.farm
        VStack(spacing: 4) {
            HStack { Knob("ui_x", "Închide", .rosu, side: 36) { session.close() }; Ink("Pescuit", 15); Spacer() }.padding(.leading, 14).padding(.top, 8)
            TimelineView(.animation(minimumInterval: 1.0 / 30, paused: start == nil)) { tl in
                let t = start.map { tl.date.timeIntervalSince($0) } ?? 0, y = fish(t)
                HStack(spacing: 14) {
                    ZStack { RoundedRectangle(cornerRadius: 16).fill(LinearGradient(colors: [Color(red: 0.45, green: 0.85, blue: 0.95), Color(red: 0.12, green: 0.45, blue: 0.72)], startPoint: .top, endPoint: .bottom)); RoundedRectangle(cornerRadius: 16).strokeBorder(Paint.ink, lineWidth: 2)
                        RoundedRectangle(cornerRadius: 10).fill(abs(y - crown) < 0.13 ? Paint.leaf : Paint.gold).opacity(0.75).frame(width: 52, height: 40).overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(.white, lineWidth: 2)).offset(y: (0.5 - crown) * 118)
                        Pic("peste", 34).offset(x: 4 * sin(t * 6), y: (0.5 - y) * 118) }.frame(width: 66, height: 150)
                    VStack(spacing: 6) { Pic("ui_undita", 48); if start != nil { Bar(part: t / length, text: span(max(0, length - t))); Ink("\(Int(min(1, inside / length) * 100))%", 17) } else if let result { Pic("peste", 34); Ink(result == 0 ? "A scăpat!" : "+\(result)", 15) } else { Note("Ține pluta pe pește", 12, .white) } }.frame(width: 92)
                }.onChange(of: tl.date) { _, d in tick(d, t) }
            }
            HStack { Pic("momeala", 22); Ink("\(f.bait)/5", 13); Plank("Aruncă", f.bait > 0 && start == nil ? .verde : .gri) { cast() } }
            Spacer(minLength: 0)
        }.frame(maxWidth: .infinity, maxHeight: .infinity).background(Timber()).focusable().focused($focus).digitalCrownRotation($crown, from: 0.1, through: 0.9, sensitivity: .medium, isContinuous: false, isHapticFeedbackEnabled: false).onAppear { focus = true }.accessibilityIdentifier("meniu")
    }
    private func cast() { guard start == nil else { return }; guard session.farm.bait > 0 else { session.say("Momeala revine în curând"); session.buzz(.failure, true); return }; focus = true; result = nil; inside = 0; last = nil; seed = .random(in: 0...6); start = Date(); session.sound.play("apa") }
    private func tick(_ d: Date, _ t: Double) {
        guard start != nil else { return }; let dt = last.map { min(0.1, d.timeIntervalSince($0)) } ?? 0; last = d; if abs(fish(t) - crown) < 0.13 { inside += dt; session.buzz(.click) }
        if t >= length { start = nil; let q = min(1, inside / length); var n = 0; for case .got(_, let k, _) in session.run(.fish(q)) ?? [] { n += k }; result = n; session.sound.play(n > 0 ? "aduna" : "refuz"); session.buzz(n > 0 ? .success : .failure, true) }
    }
}
private struct PetsPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm, c = Content.shared
        Board(title: "Prieteni", close: session.close) { now in
            HStack(spacing: 3) { Pic("ui_cupon", 20); Ink("\(f.coupons)", 13) }
            ForEach(c.petList, id: \.id) { p in Card { HStack { Pic(p.id, 50); VStack(alignment: .leading, spacing: 1) { Note(p.name, 13)
                if let k = f.pets.firstIndex(where: { $0.ref == p.id }) { if f.pets[k].hungryAt <= now { let food = f.count("morcov") >= 2 ? "morcov" : "grau"; HStack { Need(id: food, have: f.count(food), want: 2); Plank("Hrănește", .verde) { if session.act(.feedPet(k)) { session.buzz(.success, true); session.sound.play("hraneste") } } } } else { Note("Fericit încă \(span(f.pets[k].hungryAt - now))", 11) } }
                else if f.level < p.level { HStack(spacing: 2) { Pic("ui_lacat", 16); Note("Nivelul \(p.level)", 11) } } else { Plank("Adoptă", icon: "ui_cupon", amount: "\(p.coupons)", f.coupons >= p.coupons ? .verde : .gri) { if session.act(.buyPet(p.id)) { session.buzz(.success, true); session.sound.play("nivel") } } } }; Spacer(minLength: 0) } } }
        }
    }
}

// MARK: roată, premii, nivel, realizări, întrecere

private func face(_ p: Prize) -> (String, Int) { switch p { case .coins(let n): return ("ui_moneda", n); case .gems(let n): return ("ui_diamant", n); case .coupons(let n): return ("ui_cupon", n); case .item(let i, let n): return (i, n) } }
private struct WheelPanel: View {
    let session: Session; @State private var angle = 0.0; @State private var busy = false; @State private var won: Int?
    var body: some View {
        let p = Engine.wheel(level: session.farm.level, day: session.day), free = session.farm.wheelDay < session.day
        ZStack(alignment: .top) {
            Timber()
            VStack(spacing: 2) {
                HStack { Knob("ui_x", "Închide", .rosu, side: 36) { if !busy { session.close() } }; Ink("Roata", 15); Spacer() }.padding(.leading, 14).padding(.top, 8)
                ZStack {
                    ZStack { ForEach(0..<8, id: \.self) { k in Slice(k: k).fill([Paint.berry, Paint.cream, Paint.gold, Paint.sky][k % 4]); Slice(k: k).stroke(Paint.ink, lineWidth: 1.2); VStack(spacing: -2) { Pic(face(p[k]).0, 24); Ink(short(face(p[k]).1), 10) }.offset(y: -48).rotationEffect(.degrees(Double(k) * 45)) }; Circle().strokeBorder(Paint.bark, lineWidth: 5); Circle().strokeBorder(Paint.ink, lineWidth: 1.2); Pic("b_galben", 30) }.frame(width: 148, height: 148).rotationEffect(.degrees(angle))
                    Pic("fx_indica", 24).offset(y: -76)
                }
                if let won, !busy { HStack { Pic(face(p[won]).0, 24); Ink("+\(short(face(p[won]).1))", 15) } } else { Plank(free ? "Învârte" : "Revino mâine", free && !busy ? .verde : .gri) { spin() } }
            }
        }.accessibilityIdentifier("meniu")
    }
    private func spin() {
        guard !busy else { return }; guard let e = session.run(.spin(session.day)) else { return }; var w = 0; for case .chest(let k) in e { w = k }; busy = true
        withAnimation(.timingCurve(0.12, 0.7, 0.2, 1, duration: 3.6)) { angle = 360 * 5 - Double(w) * 45 }
        Task { @MainActor in for k in 0..<22 { try? await Task.sleep(for: .seconds(0.05 + Double(k * k) * 0.0008)); session.sound.play("roata"); session.buzz(.click) }; try? await Task.sleep(for: .seconds(0.7)); busy = false; won = w; session.sound.play("diamant"); session.buzz(.success, true) }
    }
    private struct Slice: Shape { let k: Int; func path(in r: CGRect) -> Path { var p = Path(); let c = CGPoint(x: r.midX, y: r.midY); p.move(to: c); p.addArc(center: c, radius: r.width / 2 - 2, startAngle: .degrees(Double(k) * 45 - 112.5), endAngle: .degrees(Double(k) * 45 - 67.5), clockwise: false); p.closeSubpath(); return p } }
}
private struct PrizePanel: View {
    let session: Session, item: String, n: Int; @State private var big = false
    var body: some View { VStack(spacing: 8) { Spacer(); Ink("Ai găsit!", 18); Pic(item, 84).scaleEffect(big ? 1 : 0.2); Ink("+\(n)", 22); Plank("Ia", .verde) { session.close() }; Spacer() }.frame(maxWidth: .infinity).background(Timber()).onAppear { withAnimation(.spring(duration: 0.5, bounce: 0.5)) { big = true } }.accessibilityIdentifier("meniu") }
}
private struct LevelPanel: View {
    let session: Session, level: Int; @State private var big = false
    var body: some View {
        let u = Content.shared.unlocks(at: level), f = Content.shared.rules.features.filter { $0.value == level }.keys.sorted()
        let names = ["camion": "Comenzi", "taraba": "Tarabă", "ziar": "Ziar", "vizitatori": "Vizitatori", "roata": "Roata norocului", "cufere": "Cufere ascunse", "extindere": "Teren nou", "realizari": "Realizări", "editare": "Mutarea lucrurilor", "decoratiuni": "Decorațiuni", "prietenos": "Prieteni", "ajutor": "Miron ajută", "barca": "Barca", "intrecere": "Întrecerea satelor", "mina": "Mina veche", "pescuit": "Pescuit", "oras": "Trenul spre sat"]
        Board(title: "Nivel nou!", close: session.close) { _ in
            ZStack { Pic("ui_stea", 104).scaleEffect(big ? 1 : 0.3).rotationEffect(.degrees(big ? 0 : -120)); Ink("\(level)", 34) }.onAppear { withAnimation(.spring(duration: 0.7, bounce: 0.45)) { big = true } }
            HStack { Pic("ui_diamant", 22); Ink("+\(2 + (level % 5 == 0 ? 3 : 0))", 15); if level >= 8 { Pic("ui_cupon", 22); Ink("+\(1 + level / 10)", 15) } }
            if !f.isEmpty { Card { VStack(spacing: 2) { ForEach(f, id: \.self) { Note(names[$0] ?? $0, 14) } } } }
            if !u.isEmpty { Card { VStack(spacing: 4) { Note("Acum poți avea", 12); LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 3), spacing: 4) { ForEach(u, id: \.self) { i in VStack(spacing: 0) { Pic(Content.shared.buildings[i] == nil ? i : "c_" + i, 40); Note(Content.shared.name(i), 10).multilineTextAlignment(.center) } } } } } }
            Plank("Mai departe", .verde) { session.close() }
        }
    }
}
private struct AwardsPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm
        Board(title: "Realizări", close: session.close) { _ in ForEach(Content.shared.achievements, id: \.id) { a in let t = f.claimed[a.id] ?? 0, done = t >= a.goals.count, goal = a.goals[min(t, a.goals.count - 1)], n = f.counters[a.counter] ?? 0
            Card { VStack(spacing: 3) { HStack(spacing: 0) { Note(a.name, 13); Spacer(minLength: 2); ForEach(0..<a.goals.count, id: \.self) { Pic("ui_stea", 15).opacity($0 < t ? 1 : 0.22) } }
                if done { Pic("ui_bifa", 22) } else if n >= goal { Plank("Ia", icon: "ui_diamant", amount: "\([2, 5, 12][min(t, 2)])", .galben) { if session.act(.claim(a.id)) { session.buzz(.success, true) } } } else { Bar(part: Double(n) / Double(goal), text: "\(short(n)) / \(short(goal))") } } } } }
    }
}
private struct ContestPanel: View {
    let session: Session
    var body: some View {
        let f = session.farm, e = session.engine
        Board(title: "Întrecere", close: session.close) { now in
            if let p = f.contest.last { Card { VStack { Note("Săptămâna trecută", 12); Ink("Locul \(p)", 20); Plank("Ia premiul", .galben) { if session.act(.claimContest) { session.buzz(.success, true) } } } } }
            Ink("Se încheie în \(span(Double(f.contest.week + 1) * 604800 - now))", 11)
            Card { VStack(spacing: 2) { ForEach(Array((e.rivals(now) + [("Ferma ta", f.contest.points)]).sorted { $0.1 > $1.1 }.enumerated()), id: \.offset) { k, r in HStack { Ink("\(k + 1)", 13); Note(r.0, 12, r.0 == "Ferma ta" ? Color(red: 0.25, green: 0.5, blue: 0.1) : Paint.ink); Spacer(); Note("\(r.1)", 12) } } } }
            ForEach(f.contest.tasks.indices, id: \.self) { k in let t = f.contest.tasks[k], n = e.taskProgress(k); Card { VStack(spacing: 3) { HStack { Note(Engine.taskName(t.counter), 12); Spacer(); Pic("ui_trofeu", 16); Note("\(t.points)", 12) }; if t.claimed { Pic("ui_bifa", 22) } else if n >= t.goal { Plank("Gata", .galben) { if session.act(.claimTask(k)) { session.buzz(.success, true) } } } else { Bar(part: Double(n) / Double(t.goal), text: "\(n) / \(t.goal)") } } } }
        }
    }
}

// MARK: teren, setări, diagnostic

private struct ZonePanel: View {
    let session: Session, id: String
    var body: some View {
        let f = session.farm, c = Content.shared, z = c.land.zones.first { $0.id == id }
        Board(title: z?.name ?? "", close: session.close) { _ in if let z { let near = session.reach(z), needs = Dictionary(uniqueKeysWithValues: c.rules.landMaterials.map { ($0, z.need) })
            Card { VStack(spacing: 6) { Pic("ui_harta", 52)
                if f.level < z.level { HStack(spacing: 3) { Pic("ui_lacat", 20); Note("De la nivelul \(z.level)", 13) } } else if !near { Note("Deschide întâi terenul vecin", 13).multilineTextAlignment(.center) }
                Needs(farm: f, needs: needs)
                Plank("Cumpără", icon: "ui_moneda", amount: short(z.coins), f.level >= z.level && near && f.has(needs) && f.coins >= z.coins ? .verde : .gri) { if session.act(.expand(id)) { session.buzz(.success, true); session.close() } } } } } }
    }
}
private struct SettingsPanel: View {
    let session: Session; @State private var taps = 0
    var body: some View {
        let s = session.farm.settings
        Board(title: "Setări", close: session.close) { _ in
            flag("Sunete", "ui_nota", s.sound) { $0.sound.toggle() }; flag("Muzică", "ui_nota", s.music) { $0.music.toggle() }; flag("Vibrații", "ui_mana", s.haptics) { $0.haptics.toggle() }; flag("Notificări", "ui_clopot", s.notifications) { $0.notifications.toggle() }
            if s.notifications { Card { VStack(spacing: 3) { Note("Ore de liniște", 12); hours("De la", s.quietFrom) { k in { $0.quietFrom = ($0.quietFrom + k + 24) % 24 } }; hours("Până la", s.quietTo) { k in { $0.quietTo = ($0.quietTo + k + 24) % 24 } } } } }
            Button { taps += 1; if taps >= 5 { taps = 0; session.panel = .diagnostics; session.buzz(.success, true) } } label: { Ink("Versiunea \(FarmInfo.version)", 12).frame(maxWidth: .infinity, minHeight: 40).contentShape(Rectangle()) }.buttonStyle(.plain).accessibilityLabel("Versiunea \(FarmInfo.version)")
        }
    }
    private func flag(_ t: String, _ i: String, _ on: Bool, _ edit: @escaping (inout FarmCore.Settings) -> Void) -> some View { Button { session.change(edit); session.buzz(.click) } label: { Card { HStack { Pic(i, 28); Note(t, 14); Spacer(minLength: 0); Ink(on ? "Da" : "Nu", 13).frame(width: 40, height: 26).background(Capsule().fill(on ? Paint.leaf : Paint.ash)).overlay(Capsule().strokeBorder(Paint.ink, lineWidth: 1.5)) } } }.buttonStyle(Squash()).accessibilityLabel("\(t): \(on ? "da" : "nu")") }
    private func hours(_ t: String, _ h: Int, _ edit: @escaping (Int) -> (inout FarmCore.Settings) -> Void) -> some View { HStack(spacing: 2) { Note(t, 12); Spacer(minLength: 0); Knob("ui_minus", "\(t) mai devreme", side: 30) { session.change(edit(-1)) }; Ink("\(h):00", 13).frame(width: 44); Knob("ui_plus", "\(t) mai târziu", side: 30) { session.change(edit(1)) } } }
}
private struct DiagnosticsPanel: View {
    let session: Session, onTest: () -> Void
    var body: some View {
        Board(title: "Diagnostic", close: session.close) { _ in
            Card { VStack(spacing: 3) { Ink(String(format: "%.0f FPS", session.fps), 20, session.fps >= 59 ? .green : .orange); Note(String(format: "Memorie %.0f MB", memory()), 12); Note(session.figures, 12).multilineTextAlignment(.center); Note("Temperatură: " + ["normală", "caldă", "mare", "critică"][min(3, ProcessInfo.processInfo.thermalState.rawValue)] + (ProcessInfo.processInfo.isLowPowerModeEnabled ? "\nMod economic pornit" : ""), 12) } }
            Plank(session.farm.settings.showFPS ? "Ascunde FPS" : "Arată FPS", .albastru) { session.change { $0.showFPS.toggle() } }
            Plank("Test de 3 minute", .verde, action: onTest); Note("Rulează pe o fermă de probă. Salvarea ta nu se schimbă.", 11, Paint.cream).multilineTextAlignment(.center)
        }
    }
}
/// Memoria folosită de aplicație, în MB.
func memory() -> Double {
    var i = task_vm_info_data_t(), n = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<natural_t>.size)
    let r = withUnsafeMutablePointer(to: &i) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(n)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &n) } }
    return r == KERN_SUCCESS ? Double(i.phys_footprint) / 1_048_576 : 0
}
