import FarmCore
import SpriteKit

/// Măsoară cadrele: viteza din ultimele două secunde și, la cerere, un test întreg.
struct Meter {
    private var ring = [Double](repeating: 1.0 / 60, count: 120), at = 0, sum = 2.0, low = 0.0, good = 0.0
    private(set) var fps = 60.0, quality = 2, drops = 0; var cpu = 0.0
    struct Run { var frames = 0, time = 0.0, worst = 0.0, cpu = 0.0, nodes = 0; private var bins = [Int](repeating: 0, count: 101)
        mutating func add(_ real: Double, _ c: Double) { frames += 1; time += real; cpu += c; worst = max(worst, real); bins[min(100, Int(real * 1000))] += 1 }
        /// Timpul sub care stau `q` din cadre, în milisecunde.
        func at(_ q: Double) -> Int { var n = 0; for (k, b) in bins.enumerated() { n += b; if Double(n) >= Double(frames) * q { return k + 1 } }; return 101 }
        var fps: Double { time > 0 ? Double(frames) / time : 0 }; var slow: Int { bins[20...].reduce(0, +) }; var share: Double { frames > 0 ? Double(slow) / Double(frames) * 100 : 0 }
        var pass: Bool { frames > 100 && fps >= 59 && share < 1 }
        var text: String { String(format: "%@\n%.1f FPS în medie\n%.2f%% cadre peste 20 ms\np95 %d ms, p99 %d ms\ncel mai lung %.0f ms\nprocesor %.1f ms pe cadru\nnoduri %d", pass ? "TRECUT" : "PICAT", fps, share, at(0.95), at(0.99), worst * 1000, frames > 0 ? cpu / Double(frames) * 1000 : 0, nodes) } }
    var run: Run?, recent = Run()
    /// `real` este timpul dintre două cadre. O pauză mai lungă de o secundă înseamnă că jocul a fost ascuns, nu că a sacadat.
    mutating func frame(_ real: Double, _ now: Double) {
        guard real < 1, real > 0 else { return }; sum += real - ring[at]; ring[at] = real; at = (at + 1) % ring.count; fps = min(60, Double(ring.count) / max(0.1, sum))
        recent.add(real, cpu); if recent.frames > 1800 { recent = Run() }; run?.add(real, cpu)
        low = fps < 58 ? low + real : 0; good = fps > 59.3 ? good + real : 0
        if low > 2, quality > 0 { quality -= 1; drops += 1; low = 0 }; if good > 45, quality < 2, drops < 3 { quality += 1; good = 0 }
    }
}

/// Tot ce mișcă fără să schimbe jocul: fum, fluturi, vânt, umbre de nori, zboruri spre siloz, lumina serii.
@MainActor final class Life {
    private unowned let s: FarmScene
    private struct Mote { let node: SKSpriteNode; var vx = 0.0, vy = 0.0, g = 0.0, age = 0.0, life = 0.0, grow = 0.0, alpha = 1.0, spin = 0.0 }
    private struct Moth { let node: SKSpriteNode; var x = 0.0, y = 0.0, a = 0.0, t = 0.0 }
    private var motes: [Mote] = [], next = 0, moths: [Moth] = [], clouds: [SKSpriteNode] = [], glints: [(node: SKSpriteNode, t: Double)] = [], tint = SKSpriteNode(color: .black, size: .zero), night = 0.0
    private var puff = 0.0, stroll = 1.0, leaf = 2.0, light = 0.0, tremor = 0.0, clock = 0.0, arrow: SKSpriteNode?, birds: [SKSpriteNode] = []
    var stubble: [Int: Double] = [:]

    init(_ scene: FarmScene) {
        s = scene
        for _ in 0..<44 { let n = SKSpriteNode(); n.isHidden = true; n.zPosition = 160; s.world.addChild(n); motes.append(Mote(node: n)) }
        for k in 0..<3 { if let n = s.atlas.sprite("fx_fluture") { n.color = [SKColor(red: 1, green: 0.76, blue: 0.2, alpha: 1), SKColor(red: 0.55, green: 0.75, blue: 1, alpha: 1), SKColor(red: 1, green: 0.55, blue: 0.7, alpha: 1)][k]; n.colorBlendFactor = 0.85; n.zPosition = 158; s.world.addChild(n); moths.append(Moth(node: n, x: s.lens.x + Double(k) * 90 - 90, y: s.lens.y, a: Double(k), t: Double(k) * 1.7)) } }
        for k in 0..<2 { if let n = s.atlas.sprite("fx_umbra") { n.size = CGSize(width: 780, height: 380); n.alpha = 0.5; n.zPosition = 155; n.position = CGPoint(x: Double(k) * 900 - 500, y: -900 - Double(k) * 500); s.world.addChild(n); clouds.append(n) } }
        for k in 0..<9 { if let n = s.atlas.sprite("fx_stea") { n.blendMode = .add; n.zPosition = -5; n.isHidden = true; s.world.addChild(n); glints.append((n, Double(k) * 0.37)) } }
        tint.blendMode = .multiply; tint.zPosition = 900; tint.anchorPoint = .zero; tint.isHidden = true; s.addChild(tint); evening()
    }
    func clear() { motes = []; moths = []; clouds = []; glints = []; stubble = [:]; tint.removeFromParent() }

    // MARK: animale

    /// Purtările: 0 repaus, 1 gata, 2 mănâncă, 3 merge, 4 fericit. Fiecare are opt cadre.
    func play(_ b: FarmScene.Beast, _ state: Int, for t: Double = 0) {
        b.state = state; b.until = t > 0 ? clock + t : 0; let f = b.runs.count >= 40 ? Array(b.runs[(state * 8)..<(state * 8 + 8)]) : b.runs
        guard f.count > 1 else { return }; b.node.run(.repeatForever(.animate(with: f.map(\.texture), timePerFrame: [0.17, 0.15, 0.13, 0.1, 0.09][state])), withKey: "purtare")
    }
    private func walk(_ b: FarmScene.Beast) {
        guard b.runs.count >= 40, b.state < 2 else { return }; let to = CGPoint(x: b.home.x + .random(in: -26...26), y: b.home.y + .random(in: -13...13)), d = hypot(to.x - b.node.position.x, to.y - b.node.position.y), t = max(0.6, d / 24)
        play(b, 3, for: t); b.node.xScale = to.x < b.node.position.x ? 1 : -1; let shift = CGVector(dx: to.x - b.node.position.x, dy: to.y - b.node.position.y); b.node.run(.move(to: to, duration: t)); b.shade?.run(.move(by: shift, duration: t))
    }

    // MARK: particule

    private func mote(_ name: String, _ x: Double, _ y: Double, scale: Double = 1, vx: Double = 0, vy: Double = 0, g: Double = 0, life: Double = 0.8, grow: Double = 0, alpha: Double = 1, spin: Double = 0, tint: SKColor? = nil) {
        guard let a = s.atlas[name], s.onScreen(x, y) else { return }; next = (next + 1) % motes.count; let n = motes[next].node
        n.texture = a.texture; n.size = CGSize(width: a.size.width * scale, height: a.size.height * scale); n.anchorPoint = CGPoint(x: 0.5, y: 0.5); n.setScale(1); n.position = CGPoint(x: x, y: -y); n.zRotation = 0; n.alpha = alpha; n.isHidden = false; n.colorBlendFactor = tint == nil ? 0 : 1; if let tint { n.color = tint }
        motes[next].vx = vx; motes[next].vy = vy; motes[next].g = g; motes[next].age = 0; motes[next].life = life; motes[next].grow = grow; motes[next].alpha = alpha; motes[next].spin = spin
    }
    func burst(_ x: Double, _ y: Double, _ name: String, _ n: Int) {
        for _ in 0..<(s.meter.quality == 0 ? n / 2 : n) { mote(name, x + .random(in: -24...24), y - 14 + .random(in: -12...8), scale: .random(in: 0.7...1.1), vx: .random(in: -70...70), vy: .random(in: 50...130), g: name == "fx_fum" ? 90 : 260, life: .random(in: 0.5...0.8), grow: name == "fx_fum" ? 1 : 0, spin: .random(in: -5...5)) }
    }
    func confetti() {
        let c: [SKColor] = [.init(red: 1, green: 0.8, blue: 0.2, alpha: 1), .init(red: 0.95, green: 0.3, blue: 0.25, alpha: 1), .init(red: 0.4, green: 0.8, blue: 0.3, alpha: 1), .init(red: 0.3, green: 0.65, blue: 0.95, alpha: 1)]
        for k in 0..<30 { mote("fx_punct", s.lens.x + .random(in: -150...150), s.lens.y - 150 + .random(in: -40...40), scale: .random(in: 0.7...1.2), vx: .random(in: -60...60), vy: .random(in: 20...120), g: 210, life: 1.7, spin: 6, tint: c[k % 4]) }
    }
    func shake() { tremor = 0.25 }

    /// De unde iese fumul sau aburul fiecărei clădiri: (la dreapta, în sus) în pixeli de hartă și felul lui.
    static let vents: [String: (Double, Double, String)] = {
        let p: [String: (Double, Double, Double, String)] = ["cuptor": (-0.42, -0.1, 1.8, "fum"), "laptarie": (0.62, 0, 1.3, "nota"), "zaharie": (0.42, -0.1, 0.9, "abur"), "floricele": (0, 0, 2.4, "sare"), "gratar": (-0.38, 0, 2.2, "fum"), "placintarie": (0, 0, 1.3, "abur"), "presa": (0.72, 0, 0.3, "picur"), "razboi": (0.3, 0, 0.7, "stea"), "cazan": (0, 0, 1.05, "abur"), "cofetarie": (0, 0, 2.1, "stea"), "bucatarie": (-0.5, -0.45, 2.05, "fum"), "topitorie": (-0.12, 0, 2.9, "foc"), "croitorie": (0, 0.15, 2.0, "stea"), "moara": (0.86, 0, 0.3, "faina")]
        return p.mapValues { ((($0.1 - $0.0) * 64), $0.2 * 69.5 - ($0.0 + $0.1) * 41, $0.3) }
    }()
    private func vent(_ p: FarmScene.Piece, _ ref: String) {
        guard let v = Life.vents[ref] else { return }; let x = p.x + v.0, y = p.y - v.1
        switch v.2 {
        case "fum": mote("fx_fum", x, y, scale: 0.7, vx: 9, vy: 34, life: 2.1, grow: 1.1, alpha: 0.75)
        case "abur": mote("fx_fum", x + .random(in: -12...12), y, scale: 0.55, vx: .random(in: -5...8), vy: 30, life: 1.4, grow: 0.8, alpha: 0.6)
        case "faina": mote("fx_fum", x + .random(in: -14...14), y, scale: 0.4, vx: .random(in: -8...8), vy: 10, life: 1.0, grow: 0.9, alpha: 0.6)
        case "foc": mote("fx_punct", x + .random(in: -8...8), y, scale: 0.6, vx: .random(in: -16...16), vy: 60, g: 26, life: 1.0, tint: SKColor(red: 1, green: 0.6, blue: 0.15, alpha: 1)); mote("fx_fum", x, y, scale: 0.6, vx: 8, vy: 36, life: 1.8, grow: 1.1, alpha: 0.5)
        case "sare": mote("fx_punct", x, y, scale: 0.75, vx: .random(in: -45...45), vy: 95, g: 250, life: 0.8, tint: SKColor(red: 1, green: 0.96, blue: 0.82, alpha: 1))
        case "picur": mote("fx_punct", x, y - 14, scale: 0.6, vy: -4, g: 120, life: 0.45, tint: SKColor(red: 1, green: 0.68, blue: 0.2, alpha: 1))
        default: mote("fx_stea", x + .random(in: -20...20), y + .random(in: -10...10), scale: 0.8, vy: 14, life: 0.9, spin: 2)
        }
    }

    // MARK: zboruri

    private func home(_ kind: String) -> CGPoint? { guard let t = s.session.farm.things.first(where: { $0.kind == kind }), let p = s.pieces[t.id] else { return nil }; return s.spot(p.x, p.y - 60) }
    /// Produsul zboară în arc spre siloz sau hambar, ori spre colțul ecranului dacă ele nu se văd.
    func fly(_ icon: String, from p: FarmScene.Piece?, n: Int, lane: Int, home kind: String) {
        guard let p, let i = s.atlas.icon(icon, 34) else { return }; let a = s.spot(p.x, p.y - 20); var b = home(kind) ?? CGPoint(x: 30, y: s.size.height - 30)
        b.x = min(max(b.x, -20), s.size.width + 20); b.y = min(max(b.y, -20), s.size.height + 20); arc(i, a, b, wait: Double(lane) * 0.05, rise: 46)
        if n > 1 { let t = SKLabelNode(text: "+\(n)"); t.fontName = "AvenirNext-Heavy"; t.fontSize = 15; t.fontColor = .white; t.position = CGPoint(x: a.x + 14, y: a.y + 8); t.zPosition = 41; s.over.addChild(t); t.run(.sequence([.group([.moveBy(x: 0, y: 26, duration: 0.7), .fadeOut(withDuration: 0.7)]), .removeFromParent()])) }
    }
    func coins(_ n: Int, from p: FarmScene.Piece?) {
        let a = p.map { s.spot($0.x, $0.y - 20) } ?? CGPoint(x: s.size.width / 2, y: s.size.height * 0.45)
        for k in 0..<min(6, 2 + n / 20) { if let i = s.atlas.icon("ui_moneda", 22) { arc(i, CGPoint(x: a.x + .random(in: -16...16), y: a.y + .random(in: -10...10)), CGPoint(x: 58, y: s.size.height - 22), wait: Double(k) * 0.06, rise: 24) } }
    }
    private func arc(_ i: SKSpriteNode, _ a: CGPoint, _ b: CGPoint, wait: Double, rise: Double) {
        guard s.over.children.count < 26 else { return }; i.position = a; i.zPosition = 40; i.setScale(0.4); s.over.addChild(i)
        let q = CGMutablePath(); q.move(to: a); q.addQuadCurve(to: b, control: CGPoint(x: (a.x + b.x) / 2, y: max(a.y, b.y) + rise)); let go = SKAction.follow(q, asOffset: false, orientToPath: false, duration: 0.5); go.timingMode = .easeIn
        i.run(.sequence([.wait(forDuration: wait), .group([.scale(to: 1.1, duration: 0.14), .moveBy(x: 0, y: 10, duration: 0.14)]), .group([go, .scale(to: 0.7, duration: 0.5)]), .removeFromParent()]))
    }
    /// Camionul pleacă sau se întoarce pe drum.
    func drive(away: Bool) {
        guard let c = s.atlas.sprite("camion") else { return }; let a = s.at(27, 20.7), b = s.at(27, 30); c.position = away ? a : b; c.zPosition = 10 + 48; if !away { c.xScale = 1 }; s.world.addChild(c)
        let m = SKAction.move(to: away ? b : a, duration: 2.2); m.timingMode = away ? .easeIn : .easeOut; c.run(.sequence([m, .removeFromParent()])); let p = Iso.point(27, 20.7); burst(p.x, p.y, "fx_fum", 5)
    }

    // MARK: seară și vânt

    /// Lumina din ferestre și felinare; se vede doar seara.
    func lamps(_ p: FarmScene.Piece, _ t: Thing) {
        let spots: [(Double, Double, Double)] = t.kind == "casa" ? [(-46, 34, 90), (40, 40, 80)] : t.kind == "cladire" ? [(-24, 34, 80)] : [(0, 78, 130)]
        for q in spots { if let n = s.atlas.sprite("fx_lumina") { n.size = CGSize(width: q.2, height: q.2); n.anchorPoint = CGPoint(x: 0.5, y: 0.5); n.position = CGPoint(x: p.x + q.0, y: -p.y + q.1); n.zPosition = 156; n.blendMode = .add; n.alpha = night * 0.8; n.isHidden = night < 0.05; s.world.addChild(n); p.night.append(n) } }
    }
    private func evening() {
        let d = Calendar.current.dateComponents([.hour, .minute], from: Date()), h = s.session.hour ?? Double(d.hour ?? 12) + Double(d.minute ?? 0) / 60
        func ramp(_ a: Double, _ b: Double) -> Double { min(1, max(0, (h - a) / (b - a))) }; let dusk = ramp(17.5, 19.5), dark = ramp(19.5, 21.5), dawn = 1 - ramp(5.5, 7.5); night = max(dark, h < 8 ? dawn : 0); let warm = h > 12 ? dusk * (1 - dark) : 0
        tint.size = s.size; tint.color = SKColor(red: 1 - night * 0.46, green: 1 - night * 0.40 - warm * 0.16, blue: 1 - night * 0.14 - warm * 0.34, alpha: 1); tint.isHidden = night + warm < 0.03
        for p in s.pieces.values { for n in p.night { n.alpha = night * 0.8; n.isHidden = night < 0.05 } }
    }
    /// Săgeata care arată următorul pas din tutorial.
    func point(at p: (x: Double, y: Double)?) {
        guard let p else { arrow?.removeFromParent(); arrow = nil; return }; let q = CGPoint(x: p.x, y: -p.y + 74)
        if arrow == nil, let a = s.atlas.sprite("fx_indica") { a.anchorPoint = CGPoint(x: 0.5, y: 0); a.zPosition = 157; s.world.addChild(a); a.run(.repeatForever(.sequence([.scale(to: 1.15, duration: 0.35), .scale(to: 0.92, duration: 0.35)]))); arrow = a }
        arrow?.position = CGPoint(x: q.x, y: q.y + 8 * sin(clock * 5))
    }

    func update(_ dt: Double, _ now: Double) {
        clock += dt; let q = s.meter.quality
        for k in motes.indices where !motes[k].node.isHidden {
            motes[k].age += dt; let m = motes[k], t = m.age / m.life; if t >= 1 { m.node.isHidden = true; continue }
            motes[k].vy -= m.g * dt; m.node.position.x += m.vx * dt; m.node.position.y += m.vy * dt; m.node.alpha = m.alpha * (1 - t * t); if m.grow != 0 { m.node.setScale(1 + m.grow * t) }; if m.spin != 0 { m.node.zRotation += m.spin * dt }
        }
        for k in moths.indices {
            let n = moths[k].node; n.isHidden = q == 0 || night > 0.6; if n.isHidden { continue }; moths[k].t += dt; let t = moths[k].t; moths[k].a += sin(t * 0.9 + Double(k)) * dt * 2.2; moths[k].x += cos(moths[k].a) * 34 * dt; moths[k].y += sin(moths[k].a) * 20 * dt
            if abs(moths[k].x - s.lens.x) > 260 / s.lens.zoom || abs(moths[k].y - s.lens.y) > 300 / s.lens.zoom { moths[k].x = s.lens.x + .random(in: -140...140); moths[k].y = s.lens.y + .random(in: -140...140) }
            n.position = CGPoint(x: moths[k].x, y: -moths[k].y + 26 + 6 * sin(t * 5)); n.xScale = 0.25 + 0.75 * abs(sin(t * 11)); n.zRotation = 0.3 * sin(t)
        }
        for k in clouds.indices { let n = clouds[k]; n.isHidden = q < 1; n.position.x += 11 * dt; if n.position.x > 1500 { n.position = CGPoint(x: -1500, y: -.random(in: 500...2400)) } }
        for k in glints.indices {
            glints[k].t += dt * 0.7; let n = glints[k].node; if glints[k].t > 1 { glints[k].t = 0; let gy = Iso.cell(s.lens.x, s.lens.y).y + .random(in: -7...7), c = k % 4 == 3 ? Iso.point(7.4 + .random(in: -1.4...1.4), 17.6 + .random(in: -1.4...1.4)) : Iso.point(.random(in: 30.4...35.4), gy); n.position = CGPoint(x: c.x, y: -c.y) }
            n.isHidden = q == 0 || !s.onScreen(n.position.x, -n.position.y); if !n.isHidden { n.alpha = 0.85 * sin(glints[k].t * .pi); n.setScale(0.5 + 0.5 * sin(glints[k].t * .pi)) }
        }
        puff += dt; if puff > (q == 2 ? 0.34 : 0.7) { puff = 0; for p in s.pieces.values where !p.away { if let b = p.busy { vent(p, b) } } }
        stroll -= dt; if stroll < 0 { stroll = .random(in: 0.5...1.3); let near = s.movers.filter { !$0.away }.flatMap(\.beasts).filter { $0.state < 2 }; if q > 0, let b = near.randomElement() { walk(b) } }
        for p in s.movers where !p.away { for b in p.beasts where b.until > 0 && clock > b.until { play(b, b.base) } }
        leaf -= dt; if leaf < 0 { leaf = .random(in: 1.2...3); if q > 0 { mote("fx_frunza", s.lens.x + .random(in: -180...180), s.lens.y - .random(in: 60...180), scale: 0.6, vx: 26, vy: -24, life: 3.6, spin: 1.8) } }
        if q > 0 { for p in s.pieces.values where p.sways && !p.away { for (k, b) in p.body.enumerated() { b.zRotation = 0.022 * sin(clock * 1.7 + p.x * 0.011 + p.y * 0.007 + Double(k)) } } }
        light -= dt; if light < 0 { light = 5; evening() }
        if tremor > 0 { tremor -= dt; s.world.position.x += .random(in: -2...2); s.world.position.y += .random(in: -2...2) }
        if !stubble.isEmpty { let t = s.session.now, n = stubble.count; stubble = stubble.filter { $0.value > t }; if stubble.count != n { s.sync() } }
    }
}
