import FarmCore
import SpriteKit

/// Harta fermei. Desenează starea motorului și nu ia nicio decizie de joc.
@MainActor final class FarmScene: SKScene {
    private unowned let session: Session; private let atlas = Atlas(), world = SKNode()
    private var lens: Lens, last = 0.0, pieces: [Int: Piece] = [:], rocks: [Int: SKSpriteNode] = [:], boxes: [SKSpriteNode] = [], shown = CGRect.null
    private var finger: (x: Double, y: Double)?, grabbed = false, path: (x: Double, y: Double)?, target: (x: Double, y: Double)?, pool: [SKSpriteNode] = []
    private(set) var fps = 0; private var frames = 0, since = 0.0
    /// Tot ce se vede dintr-un lucru: corpul, umbra și bucățile care se mișcă.
    private final class Piece { var body: [SKSpriteNode] = [], shadow: SKSpriteNode?, key = "", x = 0.0, y = 0.0 }

    init(session: Session, size: CGSize) {
        self.session = session; let h = session.farm.things.first { $0.kind == "camp" }, p = Iso.point(Double(h?.x ?? 19), Double(h?.y ?? 19) - 1)
        lens = Lens(x: p.x, y: p.y, view: (size.width * 2, size.height * 2), world: (-1024, -41, 1024, 3031))
        super.init(size: size); scaleMode = .resizeFill; backgroundColor = SKColor(red: 0.62, green: 0.78, blue: 0.22, alpha: 1); addChild(world)
        for i in 0..<2 { for j in 0..<3 { if let im = Atlas.image("teren_\(i)_\(j)", "jpg") {
            let t = SKSpriteNode(texture: SKTexture(image: im), size: CGSize(width: 1025, height: 1025)); t.anchorPoint = CGPoint(x: 0, y: 1); t.position = CGPoint(x: Double(i) * 1024 - 1024, y: 41 - Double(j) * 1024); t.zPosition = -10; world.addChild(t) } } }
        place(); sync()
    }
    required init?(coder: NSCoder) { fatalError("nefolosit") }

    // MARK: oglinda stării

    /// Aduce nodurile la starea fermei; reface doar ce și-a schimbat înfățișarea.
    func sync() {
        let f = session.farm, now = session.now; var alive = Set<Int>()
        for t in f.things {
            alive.insert(t.id); let names = looks(t, now), key = names.map(\.0).joined(separator: "|") + "@\(t.x),\(t.y)"; let p = pieces[t.id] ?? Piece(); if p.key == key { continue }
            p.body.forEach { $0.removeFromParent() }; p.shadow?.removeFromParent(); p.shadow = nil; p.key = key; let s = t.size, c = Iso.point(Double(t.x) + Double(s.0) / 2, Double(t.y) + Double(s.1) / 2); p.x = c.x; p.y = c.y; let z = Iso.depth(x: t.x, y: t.y, w: s.0, h: s.1)
            if let n = names.first?.0, let u = atlas.sprite("u_" + n) { u.position = CGPoint(x: c.x, y: -c.y); u.zPosition = 1; world.addChild(u); p.shadow = u }
            p.body = names.enumerated().compactMap { k, n in
                let fr = atlas.frames(n.0); guard let a = fr.first else { return nil }; let q = Iso.point(n.1, n.2), b = SKSpriteNode(texture: a.texture, size: a.size); b.anchorPoint = a.anchor; b.position = CGPoint(x: c.x + q.x, y: -(c.y + q.y)); b.zPosition = 10 + z + (n.1 + n.2) * 0.5 + Double(k) * 0.0001
                if fr.count >= 8, t.kind == "tarc" { let m = n.3 * 8 + 8 <= fr.count ? n.3 * 8 : 0; b.run(.sequence([.wait(forDuration: Double((t.id * 7 + k * 5) % 10) / 10), .repeatForever(.animate(with: fr[m..<(m + 8)].map(\.texture), timePerFrame: 0.12))])) }
                world.addChild(b); return b
            }
            pieces[t.id] = p
        }
        for (id, p) in pieces where !alive.contains(id) { p.body.forEach { $0.removeFromParent() }; p.shadow?.removeFromParent(); pieces[id] = nil }
        let land = Content.shared.land, gone = Set(f.cleared)
        for (k, o) in land.obstacles.enumerated() { if gone.contains(k) { rocks.removeValue(forKey: k)?.removeFromParent() } else if rocks[k] == nil, let s = atlas.sprite("o_" + o.kind) { let c = Iso.point(Double(o.x) + 0.5, Double(o.y) + 0.5); s.position = CGPoint(x: c.x, y: -c.y); s.zPosition = 10 + Iso.depth(x: o.x, y: o.y, w: 1, h: 1); world.addChild(s); rocks[k] = s } }
        if boxes.count != f.chests.count { boxes.forEach { $0.removeFromParent() }; boxes = f.chests.compactMap { o in atlas.sprite("cufar").map { let c = Iso.point(Double(o.x) + 0.5, Double(o.y) + 0.5); $0.position = CGPoint(x: c.x, y: -c.y); $0.zPosition = 10 + Iso.depth(x: o.x, y: o.y, w: 1, h: 1); world.addChild($0); return $0 } } }
        shown = .null
    }
    /// Imaginile unui lucru: (nume, deplasare x, deplasare y în celule, starea animației).
    private func looks(_ t: Thing, _ now: Double) -> [(String, Double, Double, Int)] {
        switch t.kind {
        case "camp": return [("sol", 0, 0, 0)] + (t.crop.map { c in let n = "\(c)_\(t.stage(now))"; return [(atlas.has("\(n)v\(t.id % 3)") ? "\(n)v\(t.id % 3)" : n, 0, 0, 0)] } ?? [])
        case "pom": return [("\(t.ref)_\(t.left == 0 ? 0 : max(1, t.stage(now)))", 0, 0, 0)]
        case "tarc": let s = t.size; return t.animals.enumerated().map { k, a in let n = Double(k % 3), r = Double(k / 3); return (t.ref, Double(s.0) * (0.22 + 0.28 * n - 0.5), Double(s.1) * (0.3 + 0.4 * r - 0.5), a.hungry() ? 2 : a.ready(now) ? 1 : 0) }
        case "cladire": return [(t.end > now ? "c_schela" : "c_" + t.ref, 0, 0, 0)]
        case "decor": return [(t.ref, 0, 0, 0)]
        default: return [(t.kind, 0, 0, 0)]
        }
    }
    func react(_ events: [FarmEvent]) {
        sync()
        for e in events { switch e {
        case .harvested(let id), .planted(let id), .collected(let id, _), .fed(let id, _), .built(let id): if let p = pieces[id] { hop(p); burst(p.x, p.y) }
        default: break } }
    }
    private func hop(_ p: Piece) { for b in p.body where b.action(forKey: "salt") == nil { b.run(.sequence([.group([.scaleX(to: 1.12, duration: 0.07), .scaleY(to: 0.86, duration: 0.07)]), .group([.scaleX(to: 0.95, duration: 0.09), .scaleY(to: 1.08, duration: 0.09)]), .scale(to: 1, duration: 0.09)]), withKey: "salt") } }
    /// Frunze și praf dintr-o rezervă de cel mult 48 de noduri.
    private func burst(_ x: Double, _ y: Double) {
        guard let a = atlas["fx_frunza"] else { return }
        for _ in 0..<5 {
            guard pool.contains(where: { $0.parent == nil }) || pool.count < 48 else { return }
            let s = pool.first { $0.parent == nil } ?? { let n = SKSpriteNode(texture: a.texture, size: a.size); pool.append(n); return n }()
            s.position = CGPoint(x: x + .random(in: -24...24), y: -y + .random(in: 0...20)); s.zPosition = 200; s.alpha = 1; s.setScale(.random(in: 0.6...1.1)); s.zRotation = .random(in: 0...6); world.addChild(s); let dx = Double.random(in: -50...50)
            s.run(.sequence([.group([.moveBy(x: dx, y: 46, duration: 0.24), .rotate(byAngle: 2, duration: 0.24)]), .group([.moveBy(x: dx * 0.6, y: -58, duration: 0.36), .fadeOut(withDuration: 0.36)]), .removeFromParent()]))
        }
    }

    // MARK: cameră și degete

    private func place() { world.setScale(lens.zoom / 2); world.position = CGPoint(x: size.width / 2 - lens.x * lens.zoom / 2, y: size.height / 2 + lens.y * lens.zoom / 2) }
    /// Ascunde ce nu se vede, ca numărul de noduri desenate să rămână mic.
    private func cull() {
        let a = lens.map(-120, -60), b = lens.map(size.width * 2 + 120, size.height * 2 + 260), r = CGRect(x: a.x, y: a.y, width: b.x - a.x, height: b.y - a.y)
        if !shown.isNull, abs(shown.midX - r.midX) < 40, abs(shown.midY - r.midY) < 40, abs(shown.width - r.width) < 30 { return }
        shown = r; let big = r.insetBy(dx: -50, dy: -50)
        for p in pieces.values { let off = !big.contains(CGPoint(x: p.x, y: p.y)); for b in p.body where b.isHidden != off { b.isHidden = off; b.isPaused = off }; p.shadow?.isHidden = off }
        for s in rocks.values { s.isHidden = !big.contains(CGPoint(x: s.position.x, y: -s.position.y)) }
    }
    /// Punctele vin din SwiftUI: puncte de ecran, de la stânga-sus.
    func cell(_ p: CGPoint) -> (x: Double, y: Double) { let m = lens.map(p.x * 2, p.y * 2); return Iso.cell(m.x, m.y) }
    func began(_ p: CGPoint) { lens.stop(); target = nil; grabbed = session.held != nil; finger = (Double(p.x) * 2, Double(p.y) * 2); path = lens.map(p.x * 2, p.y * 2); if grabbed { let c = cell(p); session.use(c.x, c.y) } }
    func moved(_ p: CGPoint) {
        guard let f = finger else { began(p); return }; let q = (x: Double(p.x) * 2, y: Double(p.y) * 2); finger = q
        if grabbed { sweep(q) } else { lens.drag(dx: q.x - f.x, dy: q.y - f.y) }
    }
    private func sweep(_ q: (x: Double, y: Double)) {
        let m = lens.map(q.x, q.y); defer { path = m }; guard let a = path else { return }
        for c in Iso.path(from: a, to: m) { session.use(Double(c.0) + 0.5, Double(c.1) + 0.5) }
    }
    func ended(_ p: CGPoint, velocity v: CGSize, tap: Bool) {
        defer { finger = nil; grabbed = false; path = nil }
        if tap && !grabbed { let c = cell(p); session.tap(c.x, c.y) } else if !grabbed { lens.fling(vx: v.width * 2, vy: v.height * 2) }
    }
    func zoom(_ d: Int) -> Bool { lens.turn(d) }
    func look(at s: Spot) {
        switch s {
        case .thing(let id): if let t = session.farm.thing(id) { let z = t.size, c = Iso.point(Double(t.x) + Double(z.0) / 2, Double(t.y) + Double(z.1) / 2); target = (c.x, c.y - 30) }
        case .chest(let k): if session.farm.chests.indices.contains(k) { let o = session.farm.chests[k], c = Iso.point(Double(o.x) + 0.5, Double(o.y) + 0.5); target = (c.x, c.y) }
        case .truck, .stall, .visitor, .boat, .town: target = Iso.point(26.5, 20)
        }
    }
    override func update(_ now: TimeInterval) {
        let dt = last == 0 ? 1.0 / 60 : min(0.05, now - last); last = now; frames += 1; if since == 0 { since = now }; if now - since >= 1 { fps = Int((Double(frames) / (now - since)).rounded()); frames = 0; since = now }
        if grabbed, let f = finger, lens.edge(f.x, f.y, dt: dt) { sweep(f) }
        if let t = target { let k = 1 - exp(-dt * 7); lens.drag(dx: -(t.x - lens.x) * k * lens.zoom, dy: -(t.y - lens.y) * k * lens.zoom); if hypot(t.x - lens.x, t.y - lens.y) < 2 { target = nil } }
        lens.advance(dt); place(); cull()
    }
}
