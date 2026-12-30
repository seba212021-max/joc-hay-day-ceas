import Foundation

/// Unealta luată din tavă. Aceeași unealtă lucrează la atingere și la tras cu degetul peste mai multe locuri.
public enum Tool: Equatable, Hashable {
    case sickle, seed(String), feed, basket, clear(String), saw
    /// Produsul al cărui desen reprezintă unealta în tavă.
    public func icon(_ f: Farm, on t: Thing?) -> String {
        switch self {
        case .sickle: return "secera"
        case .seed(let c): return c
        case .feed: return t.flatMap { Content.shared.animals[$0.ref]?.feed } ?? "hrana"
        case .basket: return "cos"
        case .clear(let k): return k
        case .saw: return "ferastrau"
        }
    }
}
/// Ce a atins degetul pe hartă.
public enum Touch: Equatable { case thing(Int), obstacle(Int), chest(Int), locked(String), ground }

extension Farm {
    /// Lucrul de sub deget. Dacă celula este goală, se ia cel mai apropiat lucru aflat la cel mult `slack` celule: ținta rămâne mare și la zoom mic.
    public func touch(_ gx: Double, _ gy: Double, slack: Double = 0.6) -> Touch {
        let c = Content.shared; var best = Touch.ground, d = slack
        func near(_ x: Double, _ y: Double, _ w: Double, _ h: Double) -> Double { let a = max(x - gx, 0, gx - x - w), b = max(y - gy, 0, gy - y - h); return (a * a + b * b).squareRoot() }
        func offer(_ q: Double, _ t: Touch) { if q < d || (q == 0 && best == .ground) { d = q; best = t } }
        for t in things {   // la o atingere pe lângă, lucrul care este gata pare mai aproape
            let s = t.size, q = near(Double(t.x), Double(t.y), Double(s.0), Double(s.1)), done = t.kind == "camp" && t.crop != nil && t.end <= clock || t.kind == "pom" && t.left > 0 && t.end <= clock || !t.ready.isEmpty || t.animals.contains { $0.ready(clock) }
            offer(q > 0 && q < slack && done ? max(0.001, q - 0.25) : q, .thing(t.id))
        }
        for (k, o) in chests.enumerated() { offer(near(Double(o.x), Double(o.y), 1, 1), .chest(k)) }
        let gone = Set(cleared); for (k, o) in c.land.obstacles.enumerated() where zones.contains(o.zone) && !gone.contains(k) { offer(near(Double(o.x), Double(o.y), 1, 1), .obstacle(k)) }
        if best == .ground, let z = c.land.zones.first(where: { gx >= Double($0.x) && gx < Double($0.x + $0.w) && gy >= Double($0.y) && gy < Double($0.y + $0.h) }), !zones.contains(z.id) { return .locked(z.id) }
        return best
    }
    /// Uneltele potrivite pentru ce ai atins, cea mai probabilă prima. Lista goală înseamnă că se deschide un panou.
    public func tray(for t: Touch, now: Double) -> [Tool] {
        let c = Content.shared
        switch t {
        case .obstacle(let k): return c.land.obstacleKinds[c.land.obstacles[k].kind].map { [.clear($0.tool)] } ?? []
        case .thing(let id):
            guard let t = thing(id) else { return [] }
            switch t.kind {
            case "camp":
                if t.crop != nil { return t.end <= now ? [.sickle] : [] }
                let l = level, open = c.cropList.filter { $0.level <= l }
                return (open.filter { count($0.item) > 0 } + open.filter { count($0.item) == 0 }).map { .seed($0.item) }
            case "tarc":
                var a: [Tool] = []; if t.animals.contains(where: { $0.ready(now) }) { a.append(.basket) }; if t.animals.contains(where: { $0.hungry() || $0.ready(now) }) { a.append(.feed) }; return a
            case "pom": return t.left == 0 ? [.saw] : t.end <= now ? [.basket] : []
            default: return []
            }
        default: return []
        }
    }
    /// Acțiunile unei unelte într-un punct al hărții. Lista este goală dacă unealta nu se potrivește acolo.
    public func use(_ tool: Tool, at gx: Double, _ gy: Double, now: Double) -> [Action] {
        let hit = touch(gx, gy, slack: 0.001)
        switch (tool, hit) {
        case (.clear(let k), .obstacle(let n)): return Content.shared.land.obstacleKinds[Content.shared.land.obstacles[n].kind]?.tool == k ? [.clear(n)] : []
        case (_, .thing(let id)):
            guard let t = thing(id) else { return [] }
            switch (tool, t.kind) {
            case (.sickle, "camp"): return t.crop != nil && t.end <= now ? [.harvest(id)] : []
            case (.seed(let c), "camp"): return t.crop == nil ? [.plant(id, c)] : []
            case (.basket, "tarc"): return t.animals.indices.filter { t.animals[$0].ready(now) }.map { .collect(id, $0) }
            case (.feed, "tarc"): return t.animals.indices.filter { t.animals[$0].hungry() }.map { .feed(id, $0) }
            case (.basket, "pom"): return t.left > 0 && t.end <= now ? [.harvestTree(id)] : []
            case (.saw, "pom"): return t.left == 0 ? [.cutTree(id)] : []
            default: return []
            }
        default: return []
        }
    }
}
