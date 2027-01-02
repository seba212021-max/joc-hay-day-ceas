import FarmCore
import SpriteKit

/// Harta fermei. Desenează starea motorului și nu ia nicio decizie de joc.
@MainActor final class FarmScene: SKScene {
    /// Legătură tare: ecranul poate cere încă un cadru după ieșire, când nimeni altcineva nu mai ține sesiunea.
    let session: Session
    let atlas: Atlas, world = SKNode(), over = SKNode()
    var lens: Lens, pieces: [Int: Piece] = [:], live: Life!, meter = Meter()
    private var closed = false, fresh = false, turn = 0, calm = 0.0, last = 0.0, slow = 0.0, gauge = 0.0, leadStep = -1, statics: [Int: Piece] = [:], shown = CGRect.null, halo: [SKSpriteNode] = [], ghostKey = ""
    private var finger: (x: Double, y: Double)?, grabbed = false, path: (x: Double, y: Double)?, target: (x: Double, y: Double)?, hand: SKSpriteNode?, handID = ""

    /// Tot ce se vede dintr-un lucru. Când iese din cadru, nodurile lui părăsesc scena.
    final class Piece {
        var body: [SKSpriteNode] = [], flat: [SKSpriteNode] = [], beasts: [Beast] = [], key = "", x = 0.0, y = 0.0, away = false, sways = false, busy: String?, night: [SKSpriteNode] = []
        var all: [SKSpriteNode] { body + flat + night }
    }
    /// Un animal din țarc sau un prieten: cele cinci purtări și locul lui.
    final class Beast { let node: SKSpriteNode, runs: [Art]; var shade: SKSpriteNode?, home: CGPoint, state = -1, base = 0, until = 0.0; init(_ n: SKSpriteNode, _ r: [Art], _ h: CGPoint) { node = n; runs = r; home = h } }

    init(session: Session, size: CGSize) {
        self.session = session; atlas = Atlas(session.table); let h = session.farm.things.first { $0.kind == "camp" }, p = Iso.point(Double(h?.x ?? 19), Double(h?.y ?? 19) - 1)
        lens = Lens(x: p.x, y: p.y, view: (size.width * 2, size.height * 2), world: (-1024, 0, 1024, 3072))
        super.init(size: size); scaleMode = .resizeFill; backgroundColor = SKColor(red: 0.62, green: 0.78, blue: 0.22, alpha: 1); addChild(world); over.zPosition = 1000; addChild(over)
        for i in 0..<2 { for j in 0..<3 { if let x = Atlas.texture("teren_\(i)_\(j)") {
            let t = SKSpriteNode(texture: x, size: CGSize(width: 1025, height: 1025)); t.anchorPoint = CGPoint(x: 0, y: 1); t.position = CGPoint(x: Double(i) * 1024 - 1024, y: -Double(j) * 1024); t.zPosition = -10; world.addChild(t) } } }
        live = Life(self); place(); sync(); cull()
    }
    required init?(coder: NSCoder) { fatalError("nefolosit") }
    /// Eliberează tot la ieșirea din joc.
    func teardown() { closed = true; removeAllActions(); world.removeAllChildren(); over.removeAllChildren(); removeAllChildren(); pieces = [:]; statics = [:]; live.clear() }

    // MARK: oglinda stării

    /// O imagine a unui lucru, deplasată față de mijlocul lui, în celule. `shade` este numele umbrei.
    struct Look { enum Layer { case ground, soil, body }; let name: String; var shade = "", x = 0.0, y = 0.0, state = -1, layer = Layer.body, lift = 0.0, side = 0.0, deep = 0.0 }
    func at(_ x: Double, _ y: Double) -> CGPoint { let p = Iso.point(x, y); return CGPoint(x: p.x, y: -p.y) }

    /// Aduce nodurile la starea fermei; reface doar ce și-a schimbat înfățișarea.
    func sync() {
        let f = session.farm, now = session.now; var alive = Set<Int>()
        for t in f.things where t.id != session.ghost?.id { alive.insert(t.id); refresh(t, now) }
        for (id, p) in pieces where !alive.contains(id) { p.all.forEach { $0.removeFromParent() }; pieces[id] = nil }
        scenery(now); if fresh { fresh = false; shown = .null }
    }
    private func refresh(_ t: Thing, _ now: Double) {
        let l = looks(t, now), key = l.map { "\($0.name)/\($0.x)" }.joined(separator: "|") + "@\(t.x),\(t.y)", p = pieces[t.id] ?? Piece(); pieces[t.id] = p
        if p.key != key { let s = t.size; raise(p, l, x: Double(t.x) + Double(s.0) / 2, y: Double(t.y) + Double(s.1) / 2, seed: t.id); p.key = key; if t.kind == "casa" || t.kind == "cladire" && t.end <= now || t.ref == "d_felinar" { live?.lamps(p, t) } }
        if t.kind == "tarc" { for (k, b) in p.beasts.enumerated() where t.animals.indices.contains(k) { b.base = t.animals[k].ready(now) ? 1 : 0; if b.state < 0 || (b.state < 2 && b.state != b.base) { live?.play(b, b.base) } } }
        p.busy = t.kind == "cladire" && t.end <= now && !t.queue.isEmpty ? t.ref : nil
    }
    /// Plantele cresc și produsele se fac și când nu atingi nimic: câteva lucruri sunt verificate la fiecare cadru, pe rând.
    private func trickle(_ dt: Double) {
        let n = session.farm.things.count, now = session.now; for _ in 0..<min(3, n) { turn = (turn + 1) % n; let t = session.farm.things[turn]; if t.id != session.ghost?.id { refresh(t, now) } }
        calm += dt; if calm > 2 { calm = 0; scenery(now) }; if fresh { fresh = false; shown = .null }
    }
    /// Ridică nodurile unui lucru din lista lui de imagini.
    func raise(_ p: Piece, _ l: [Look], x: Double, y: Double, seed: Int) {
        fresh = true; p.all.forEach { $0.removeFromParent() }; p.body = []; p.flat = []; p.night = []; p.beasts = []; p.away = false; p.sways = l.contains { $0.layer == .soil } || l.first?.name.hasPrefix("pom_") == true || l.first?.name.hasPrefix("tufa_") == true; let c = Iso.point(x, y); p.x = c.x; p.y = c.y; let pen = l.first?.name.hasPrefix("baza_tarc") == true
        for (k, n) in l.enumerated() {
            var q = at(x + n.x, y + n.y); let depth = x + y + n.x + n.y + n.deep
            func flat(_ name: String, _ level: Double) { if let u = atlas.sprite(name) { u.position = q; u.zPosition = level + depth * 0.01 + Double(k) * 0.0001; world.addChild(u); p.flat.append(u) } }
            switch n.layer { case .ground: flat(n.name, 1); continue; case .soil: flat(n.name, 2); continue; case .body: break }
            if !n.shade.isEmpty { flat("u_" + n.shade, 3) }; let fr = atlas.frames(n.name); guard let a = fr.first else { continue }
            q.y += n.lift; q.x += n.side; let b = SKSpriteNode(texture: a.texture, size: a.size); b.anchorPoint = a.anchor; b.position = q
            // Bulele și produsele gata stau toate deasupra, pe două straturi; un țarc, cu gard și animale, este un singur bloc. Așa se desenează din puține mișcări.
            b.zPosition = n.name == "fx_balon" ? 140 + depth * 0.01 : n.name.hasPrefix("i_") ? 142 + depth * 0.01 : pen ? 10 + x + y + (depth - x - y) * 0.01 : 10 + depth + Double(k) * 0.0001
            if n.name.hasPrefix("i_") { b.setScale(0.55); b.run(.repeatForever(.sequence([.moveBy(x: 0, y: 5, duration: 0.45), .moveBy(x: 0, y: -5, duration: 0.45)]))) }
            if n.name == "fx_balon" { b.run(.repeatForever(.sequence([.scale(to: 1.06, duration: 0.6), .scale(to: 0.97, duration: 0.6)]))) }
            if fr.count == 40 || n.name.hasPrefix("p_") { let w = Beast(b, fr, q); w.shade = p.flat.last; p.beasts.append(w) } else if fr.count > 1 { b.run(.sequence([.wait(forDuration: Double((seed * 7 + k * 5) % 10) / 10), .repeatForever(.animate(with: fr.map(\.texture), timePerFrame: 0.12))])) }
            world.addChild(b); p.body.append(b)
        }
        for b in p.beasts where b.runs.count < 40 { live?.play(b, 0) }
    }
    /// Variantele unui sprite se aleg după poziție, ca lanurile să nu arate ca o tapetă.
    private func pick(_ n: String, _ t: Thing) -> String { let v = "\(n)v\((t.x * 7 + t.y * 5 + t.x * t.y) % 3)"; return atlas.has(v) ? v : n }
    private func one(_ n: String, _ s: (Int, Int)) -> [Look] { [Look(name: "baza_\(max(s.0, s.1))", layer: .ground), Look(name: n, shade: n)] }
    /// Balon cu o icoană, deasupra unui punct.
    private func bubble(_ id: String, x: Double, y: Double, lift: Double) -> [Look] { [Look(name: "fx_balon", x: x, y: y, lift: lift, deep: 3), Look(name: atlas.has("i_" + id) ? "i_" + id : "i_ui_" + id, x: x, y: y, lift: lift + 40, deep: 3.1)] }
    func looks(_ t: Thing, _ now: Double) -> [Look] {
        let s = t.size, c = Content.shared
        switch t.kind {
        case "camp":
            let g = Look(name: "baza_camp", layer: .ground), stub = live?.stubble[t.id].map { $0 > now } ?? false
            guard let k = t.crop else { return [g, Look(name: pick(stub ? "miriste" : "sol", t), layer: .soil)] }
            let n = "\(k)_\(t.stage(now))"; return [g, Look(name: pick("sol", t), layer: .soil), Look(name: pick(n, t), shade: n)]
        case "pom": let n = "\(t.ref)_\(t.left == 0 ? 3 : t.end <= now ? 2 : t.left == c.trees[t.ref]?.harvests && t.stage(now) == 0 ? 0 : 1)"; return [Look(name: n, shade: n)]
        case "tarc":
            let w = Double(s.0), h = Double(s.1); var a = [Look(name: "baza_tarc\(s.0)", layer: .ground)]
            for i in 0..<s.0 { let x = Double(i) + 0.5 - w / 2; a.append(Look(name: "gard_x", x: x, y: -h / 2 + 0.06)); a.append(Look(name: "gard_x", x: x, y: h / 2 - 0.06)) }
            for j in 0..<s.1 { let y = Double(j) + 0.5 - h / 2; a.append(Look(name: "gard_y", x: -w / 2 + 0.06, y: y)); a.append(Look(name: "gard_y", x: w / 2 - 0.06, y: y)) }
            a.append(Look(name: "gard_s", x: w / 2 - 0.06, y: h / 2 - 0.06)); let hungry = t.animals.contains { $0.hungry() }, big = s.0 > 3
            a.append(Look(name: hungry ? "troaca_goala" : "troaca", shade: "troaca", x: -w / 2 + 0.75, y: -h / 2 + 1.0))
            for k in t.animals.indices { let x = big ? [-0.75, 0.95, -0.55, 1.15][k % 4] : [-0.35, 0.75, -0.75, 0.35, 0.95, -0.05][k % 6], y = big ? [-0.55, -0.7, 0.75, 0.6][k % 4] : [-0.85, -0.6, 0.25, 0.1, 0.75, 0.85][k % 6]; a.append(Look(name: t.ref, shade: t.ref, x: x, y: y)) }
            if t.animals.contains(where: { $0.ready(now) }) { a += bubble(c.animals[t.ref]?.product ?? "ou", x: 0, y: 0, lift: 100) } else if hungry { a += bubble(c.animals[t.ref]?.feed ?? "", x: 0, y: 0, lift: 100) }
            return a
        case "cladire":
            if t.end > now { return one("c_schela", s) }
            var a = one("c_" + t.ref, s); if t.ref == "moara" { a.append(Look(name: "pale", deep: 0.5)) }
            for (k, i) in t.ready.prefix(3).enumerated() { a.append(Look(name: "i_" + i, x: 0.5, y: 0.95, lift: 6 + Double(k % 2) * 10, side: Double(k - 1) * 40 + 20, deep: 1 + Double(k) * 0.01)) }; return a
        case "decor": return [Look(name: t.ref, shade: t.ref)]
        default: return one(t.kind, s)
        }
    }

    // MARK: ce stă pe hartă fără să fie așezat de jucător

    /// Locurile de lângă drum, fiecare cu meniul lui.
    struct Prop { let name: String; let x, y: Double; let feature: String; let panel: Panel; var key: Int }
    var props: [Prop] {
        let f = session.farm; var a = [Prop(name: "panou", x: 25.7, y: 18.2, feature: "camion", panel: .orders, key: 1), Prop(name: "taraba", x: 25.7, y: 24.2, feature: "taraba", panel: .stall, key: 2), Prop(name: "cutie_ziar", x: 25.5, y: 21.9, feature: "ziar", panel: .news, key: 3),
            Prop(name: f.boat.repaired ? "ponton" : "ponton_rupt", x: 29.8, y: 21.4, feature: "barca", panel: .boat, key: 5), Prop(name: f.unlocked("pescuit") ? "ponton" : "ponton_rupt", x: 8.4, y: 18.3, feature: "pescuit", panel: .fish, key: 6),
            Prop(name: f.unlocked("mina") ? "mina" : "mina_inchisa", x: 12.3, y: 3.2, feature: "mina", panel: .mine, key: 7), Prop(name: "indicator", x: 25.6, y: 14.4, feature: "oras", panel: .town, key: 8)]
        if f.truck == nil { a.append(Prop(name: "camion", x: 27, y: 20.7, feature: "camion", panel: .orders, key: 4)) }
        if !f.boat.repaired || !f.boat.crates.isEmpty { a.append(Prop(name: f.boat.repaired ? "barca" : "barca_rupta", x: 31.7, y: 20.9, feature: "barca", panel: .boat, key: 9)) }
        return a
    }
    private func scenery(_ now: Double) {
        let f = session.farm, land = Content.shared.land; var alive = Set<Int>()
        func put(_ id: Int, _ key: String, _ l: @autoclosure () -> [Look], _ x: Double, _ y: Double) { alive.insert(id); let p = statics[id] ?? Piece(); statics[id] = p; if p.key != key { raise(p, l(), x: x, y: y, seed: id); p.key = key } }
        let gone = Set(f.cleared)
        for (k, o) in land.obstacles.enumerated() where !gone.contains(k) { put(1000 + k, o.kind, [Look(name: "o_" + o.kind, shade: "o_" + o.kind)], Double(o.x) + 0.5, Double(o.y) + 0.5) }
        for (k, o) in f.chests.enumerated() { put(5000 + o.x * 40 + o.y, "cufar", [Look(name: "cufar", shade: "cufar")], Double(o.x) + 0.5, Double(o.y) + 0.5); _ = k }
        for p in props { put(p.key, p.name, [Look(name: p.name, shade: p.name)] + (p.key == 2 && f.stall.contains { $0?.sold == true } ? bubble("ui_moneda", x: 0, y: 0, lift: 150) : []), p.x, p.y) }
        for (k, v) in f.visitors.enumerated() { put(100 + k, v.person + v.item, [Look(name: "om_" + v.person, shade: "om_" + v.person)] + bubble(v.item, x: 0, y: 0, lift: 96), 25.4, 15.9 + Double(k) * 0.75) }
        for (k, z) in land.zones.enumerated() where !f.zones.contains(z.id) { put(200 + k, "\(session.reach(z))", session.reach(z) ? [Look(name: "i_ui_lacat", lift: -20, deep: 20)] : [], Double(z.x) + 2.5, Double(z.y) + 2.5); if let s = statics[200 + k], s.flat.isEmpty, let n = atlas.sprite("fx_celula") { n.setScale(4.9); n.color = SKColor(red: 0.16, green: 0.3, blue: 0.08, alpha: 1); n.colorBlendFactor = 1; n.alpha = session.reach(z) ? 0.2 : 0.34; n.position = at(Double(z.x) + 2.5, Double(z.y) + 2.5); n.zPosition = 20 + Double(z.x + z.y) + 6; world.addChild(n); s.flat.append(n) } }
        for (k, p) in f.pets.enumerated() { let c = [(17.4, 19.4), (18.6, 17.4), (19.6, 20.4), (24.2, 19.3)][k % 4]; put(300 + k, "\(p.ref)\(p.hungryAt <= now)", [Look(name: p.ref, shade: p.ref)] + (p.hungryAt <= now ? bubble(f.count("morcov") >= 2 ? "morcov" : "grau", x: 0, y: 0, lift: 70) : []), c.0, c.1) }
        for (id, p) in statics where !alive.contains(id) { p.all.forEach { $0.removeFromParent() }; statics[id] = nil }
    }
    var movers: [Piece] { Array(pieces.values) + statics.values.filter { !$0.beasts.isEmpty } }

    // MARK: răspunsul la evenimente

    func react(_ events: [FarmEvent]) {
        for case .harvested(let id) in events where session.farm.thing(id)?.kind == "camp" { live.stubble[id] = session.now + 0.9 }
        sync(); var lane = 0
        for e in events { switch e {
        case .harvested(let id): if let p = pieces[id] { hop(p); live.burst(p.x, p.y, "fx_frunza", 6) }
        case .planted(let id), .built(let id), .moved(let id): if let p = pieces[id] { hop(p); live.burst(p.x, p.y, "fx_fum", 4) }
        case .fed(let id, let k): if let p = pieces[id], p.beasts.indices.contains(k) { live.play(p.beasts[k], 2, for: 3.2) }
        case .collected(let id, let k): if let p = pieces[id], p.beasts.indices.contains(k) { live.play(p.beasts[k], 4, for: 1.6); live.burst(p.x, p.y, "fx_stea", 4) }
        case .got(let i, let n, let id): lane += 1; if lane < 8 { live.fly(i, from: id.flatMap { pieces[$0] }, n: n, lane: lane, home: Content.shared.items[i]?.inSilo == true ? "siloz" : "hambar") }
        case .coins(let n, let id): live.coins(n, from: id.flatMap { pieces[$0] })
        case .cleared: live.shake()
        case .truckLeft: live.drive(away: true)
        case .truckBack: live.drive(away: false)
        case .level: live.confetti()
        case .zone(let z): if let q = Content.shared.land.zones.first(where: { $0.id == z }) { let c = Iso.point(Double(q.x) + 2.5, Double(q.y) + 2.5); target = c; for _ in 0..<4 { live.burst(c.x + .random(in: -150...150), c.y + .random(in: -90...90), "fx_stea", 5) } }
        default: break } }
    }
    private func hop(_ p: Piece) { for b in p.body where b.action(forKey: "salt") == nil && b.xScale > 0.9 { b.run(.sequence([.group([.scaleX(to: 1.12, duration: 0.07), .scaleY(to: 0.86, duration: 0.07)]), .group([.scaleX(to: 0.95, duration: 0.09), .scaleY(to: 1.08, duration: 0.09)]), .scale(to: 1, duration: 0.09)]), withKey: "salt") } }

    // MARK: cameră și degete

    private func place() { world.setScale(lens.zoom / 2); world.position = CGPoint(x: size.width / 2 - lens.x * lens.zoom / 2, y: size.height / 2 + lens.y * lens.zoom / 2) }
    /// Ce iese din cadru părăsește scena, ca numărul de noduri să rămână mic.
    private func cull() {
        let a = lens.map(-120, -60), b = lens.map(size.width * 2 + 120, size.height * 2 + 240), r = CGRect(x: a.x, y: a.y, width: b.x - a.x, height: b.y - a.y)
        if !shown.isNull, abs(shown.midX - r.midX) < 40, abs(shown.midY - r.midY) < 40, abs(shown.width - r.width) < 30 { return }
        shown = r; let big = r.insetBy(dx: -70, dy: -60)
        for p in Array(pieces.values) + Array(statics.values) { let off = !big.contains(CGPoint(x: p.x, y: p.y)); if off != p.away { p.away = off; for n in p.all { if off { n.removeFromParent() } else if n.parent == nil { world.addChild(n) } } } }
    }
    func onScreen(_ x: Double, _ y: Double) -> Bool { shown.contains(CGPoint(x: x, y: y)) }
    /// Punctul de hartă, adus în punctele scenei.
    func spot(_ x: Double, _ y: Double) -> CGPoint { CGPoint(x: world.position.x + x * world.xScale, y: world.position.y - y * world.yScale) }
    /// Punctele vin din SwiftUI: puncte de ecran, de la stânga-sus.
    func cell(_ p: CGPoint) -> (x: Double, y: Double) { let m = lens.map(p.x * 2, p.y * 2); return Iso.cell(m.x, m.y) }
    func began(_ p: CGPoint) {
        lens.stop(); target = nil; grabbed = session.held != nil || session.ghost != nil; finger = (Double(p.x) * 2, Double(p.y) * 2); path = lens.map(p.x * 2, p.y * 2)
        if session.ghost != nil { ghost(p) } else if grabbed { let c = cell(p); session.use(c.x, c.y); showHand(p) }
    }
    func moved(_ p: CGPoint) {
        if !session.dragging { session.dragging = true }; guard let f = finger else { began(p); return }; let q = (x: Double(p.x) * 2, y: Double(p.y) * 2); finger = q
        if session.ghost != nil { ghost(p) } else if grabbed { sweep(q); showHand(p) } else { lens.drag(dx: q.x - f.x, dy: q.y - f.y) }
    }
    private func sweep(_ q: (x: Double, y: Double)) {
        let m = lens.map(q.x, q.y); defer { path = m }; guard let a = path else { return }
        for c in Iso.path(from: a, to: m) { session.use(Double(c.0) + 0.5, Double(c.1) + 0.5) }
    }
    func ended(_ p: CGPoint, velocity v: CGSize, tap: Bool) {
        defer { session.dragging = false; finger = nil; grabbed = false; path = nil; showHand(nil) }
        if tap && !grabbed { if let q = prop(at: p) { session.open(q) } else { let c = cell(p); session.tap(c.x, c.y) } } else if !grabbed { lens.fling(vx: v.width * 2, vy: v.height * 2) }
    }
    /// Ținut apăsat pe un lucru: îl ridică pentru mutare.
    func held(_ p: CGPoint) { guard !grabbed, prop(at: p) == nil else { return }; let c = cell(p); if case .thing(let id) = session.farm.touch(c.x, c.y, slack: 0.2) { session.lift(id); grabbed = session.ghost != nil } }
    private func prop(at p: CGPoint) -> Panel? {
        let m = lens.map(p.x * 2, p.y * 2); var best: Panel?, d = 74.0
        for q in props { let c = Iso.point(q.x, q.y), w = q.name.hasPrefix("mina") || q.name.hasPrefix("barca") ? 1.5 : 1.0, e = hypot(m.x - c.x, m.y - c.y + 38) / w; if e < d { d = e; best = q.panel } }
        for k in session.farm.visitors.indices { let c = Iso.point(25.4, 15.9 + Double(k) * 0.75), e = hypot(m.x - c.x, m.y - c.y + 50); if e < min(d, 60) { d = e; best = .visitors } }
        for (k, _) in session.farm.pets.enumerated() { if let s = statics[300 + k], hypot(m.x - s.x, m.y - s.y + 25) < min(d, 48) { d = 0; best = .pets } }
        return best
    }
    /// Unealta se vede deasupra degetului, nu sub el.
    private func showHand(_ p: CGPoint?) {
        guard let p, let h = session.held else { hand?.removeFromParent(); hand = nil; handID = ""; return }
        let t: Thing? = { if case .thing(let id)? = session.picked { return session.farm.thing(id) }; return nil }(), id = h.icon(session.farm, on: t)
        if id != handID { hand?.removeFromParent(); hand = atlas.icon(id, 44); handID = id; if let hand { hand.zPosition = 50; over.addChild(hand); hand.run(.repeatForever(.sequence([.rotate(toAngle: 0.25, duration: 0.12), .rotate(toAngle: -0.15, duration: 0.12)]))) } }
        hand?.position = CGPoint(x: p.x, y: size.height - p.y + 42)
    }
    /// Se cheamă la deschiderea diagnosticului; scena stă cât este deschis un meniu.
    /// Nodurile din cadru și grupurile de desenare: un grup nou începe când, în ordinea Z, se schimbă pagina de atlas sau felul de amestec.
    func tally() -> (nodes: Int, groups: Int, bands: String) {
        var rows: [(z: CGFloat, key: Int)] = []; let all = CGRect(origin: .zero, size: size)
        func walk(_ n: SKNode, _ z: CGFloat) {
            guard !n.isHidden, n.alpha > 0 else { return }; let z = z + n.zPosition
            if let s = n as? SKSpriteNode { let a = s.convert(CGPoint(x: -s.size.width * s.anchorPoint.x, y: -s.size.height * s.anchorPoint.y), to: self), b = s.convert(CGPoint(x: s.size.width * (1 - s.anchorPoint.x), y: s.size.height * (1 - s.anchorPoint.y)), to: self); if CGRect(x: min(a.x, b.x), y: min(a.y, b.y), width: abs(a.x - b.x), height: abs(a.y - b.y)).intersects(all) { rows.append((z, atlas.sheet(s.texture) * 10 + s.blendMode.rawValue)) } }
            else if n is SKLabelNode { rows.append((z, -100)) }
            for c in n.children { walk(c, z) }
        }
        for n in children { walk(n, 0) }; rows.sort { $0.z < $1.z }
        var g = 0, last = Int.min, cuts = [Int](repeating: 0, count: 7); let edge: [CGFloat] = [1, 2, 3, 10, 150, 900]   // teren, baze, sol, umbre, obiecte, efecte, lumină și unelte
        for r in rows where r.key != last || r.key < 0 { g += 1; last = r.key; cuts[edge.firstIndex { r.z < $0 } ?? 6] += 1 }; return (rows.count, g, cuts.map(String.init).joined(separator: "+"))
    }
    func figures() { let r = meter.recent; session.fps = meter.fps; session.figures = "p95 \(r.at(0.95)) ms, p99 \(r.at(0.99)) ms\nframes over 20 ms: \(r.slow) of \(r.frames)\nCPU \(String(format: "%.1f", r.frames > 0 ? r.cpu / Double(r.frames) * 1000 : 0)) ms per frame\non screen: \(tally().nodes) nodes, \(tally().groups) draws\nquality \(meter.quality) of 2" }
    func zoom(_ d: Int) -> Bool { lens.turn(d) }
    func look(at s: Spot) {
        switch s {
        case .thing(let id): if let t = session.farm.thing(id) { let z = t.size, c = Iso.point(Double(t.x) + Double(z.0) / 2, Double(t.y) + Double(z.1) / 2); target = (c.x, c.y - 30) }
        case .chest(let k): if session.farm.chests.indices.contains(k) { let o = session.farm.chests[k]; target = Iso.point(Double(o.x) + 0.5, Double(o.y) + 0.5) }
        case .truck: target = Iso.point(26.4, 19.4)
        case .stall: target = Iso.point(25.7, 23.6)
        case .visitor: target = Iso.point(25.3, 15.8)
        case .boat: target = Iso.point(30.8, 20.8)
        case .town: target = Iso.point(25.6, 14)
        }
    }
    func glide(to x: Double, _ y: Double) { target = (x, y) }

    // MARK: așezare și mutare

    private func ghost(_ p: CGPoint) {
        guard var g = session.ghost else { return }; let c = cell(CGPoint(x: p.x, y: p.y - 34)), s = Content.shared.size(kind: g.kind, ref: g.ref)
        let x = Int((c.x - Double(s.0) / 2).rounded()), y = Int((c.y - Double(s.1) / 2).rounded()); guard x != g.x || y != g.y else { return }
        g.x = x; g.y = y; session.place(g)
    }
    /// Umbra verde sau roșie a lucrului care se așază.
    private func drawGhost() {
        let key = session.ghost.map { "\($0.kind)\($0.ref)\($0.x),\($0.y)\($0.ok)" } ?? ""; guard key != ghostKey else { return }; let was = ghostKey; ghostKey = key; halo.forEach { $0.removeFromParent() }; halo = []
        guard let g = session.ghost else { sync(); return }; if was.isEmpty { sync(); let s = Content.shared.size(kind: g.kind, ref: g.ref), c = Iso.point(Double(g.x) + Double(s.0) / 2, Double(g.y) + Double(s.1) / 2); if !onScreen(c.x, c.y) { target = c } }
        let s = Content.shared.size(kind: g.kind, ref: g.ref)
        for i in 0..<s.0 { for j in 0..<s.1 { if let n = atlas.sprite("fx_celula") { n.color = g.ok ? SKColor(red: 0.35, green: 0.9, blue: 0.2, alpha: 1) : SKColor(red: 0.95, green: 0.2, blue: 0.12, alpha: 1); n.colorBlendFactor = 1; n.alpha = 0.6; n.position = at(Double(g.x + i) + 0.5, Double(g.y + j) + 0.5); n.zPosition = 150; world.addChild(n); halo.append(n) } } }
        let c = at(Double(g.x) + Double(s.0) / 2, Double(g.y) + Double(s.1) / 2)
        let names: [String] = { switch g.kind { case "camp": return ["solv0"]; case "tarc": return ["\(g.ref).0"]; case "cladire": return ["c_" + g.ref]; case "pom": return [g.ref + "_1"]; case "decor": return [g.ref]; default: return [g.kind] } }()
        for n in names { if let b = atlas.sprite(n) { b.position = c; b.alpha = 0.85; b.zPosition = 151; world.addChild(b); halo.append(b) } }
    }

    // MARK: cadru cu cadru

    override func update(_ now: TimeInterval) {
        guard !closed else { return }
        let dt = last == 0 ? 1.0 / 60 : min(0.05, now - last), real = last == 0 ? 1.0 / 60 : now - last; last = now; meter.frame(real, now); let began = ProcessInfo.processInfo.systemUptime
        if grabbed, let f = finger, lens.edge(f.x, f.y, dt: dt) { if session.ghost != nil { ghost(CGPoint(x: f.x / 2, y: f.y / 2)) } else { sweep(f) } }
        if let r = session.route { let p = r(now); target = nil; lens.drag(dx: -(p.0 - lens.x) * min(1, dt * 3) * lens.zoom, dy: -(p.1 - lens.y) * min(1, dt * 3) * lens.zoom) }
        if let t = target { let k = 1 - exp(-dt * 7); lens.drag(dx: -(t.x - lens.x) * k * lens.zoom, dy: -(t.y - lens.y) * k * lens.zoom); if hypot(t.x - lens.x, t.y - lens.y) < 2 { target = nil } }
        lens.advance(dt); place(); cull(); live.update(dt, now); trickle(dt); slow += dt; if slow > 0.05 { slow = 0; drawGhost(); lead() }; gauge += dt; if gauge > 0.5 { gauge = 0; if session.farm.settings.showFPS || session.panel == .diagnostics { session.fps = meter.fps } }; if meter.run != nil { meter.run!.nodes = max(meter.run!.nodes, world.children.count + over.children.count) }
        meter.cpu = ProcessInfo.processInfo.systemUptime - began
    }
    /// Tutorialul: săgeata stă peste următorul lucru, iar la pas nou harta alunecă până la el.
    private func lead() {
        guard let h = session.hint, session.held == nil, session.panel == nil, let id = h.thing, let t = session.farm.thing(id) else { live.point(at: nil); return }
        let s = t.size, c = Iso.point(Double(t.x) + Double(s.0) / 2, Double(t.y) + Double(s.1) / 2); live.point(at: (c.x, c.y)); if leadStep != session.farm.tutorial { leadStep = session.farm.tutorial; look(at: .thing(id)) }
    }
}
