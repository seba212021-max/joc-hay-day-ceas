import Foundation

public struct Animal: Codable, Equatable { public var start = 0.0; public var end: Double?
    public func hungry() -> Bool { end == nil }
    public func ready(_ now: Double) -> Bool { end.map { $0 <= now } ?? false } }
public struct Job: Codable, Equatable { public var item: String; public var start, end: Double }

/// Orice lucru așezat pe teren: câmp, țarc, clădire, pom, decor, casă, siloz, hambar.
public struct Thing: Codable, Equatable, Identifiable {
    public var id: Int; public var kind: String; public var ref = ""; public var x, y: Int
    public var crop: String?, start = 0.0, end = 0.0           // câmp și pom; la clădiri, sfârșitul construcției
    public var animals: [Animal] = []
    public var queue: [Job] = [], ready: [String] = [], slots = 0
    public var left = 0                                        // recolte rămase la pom
    init(id: Int, kind: String, ref: String = "", x: Int, y: Int) { self.id = id; self.kind = kind; self.ref = ref; self.x = x; self.y = y }
    public var size: (Int, Int) { Content.shared.size(kind: kind, ref: ref) }
    /// 0…3, stadiul vizibil al plantei.
    public func stage(_ now: Double) -> Int { crop == nil && kind == "camp" ? -1 : now >= end ? 3 : min(2, max(0, Int((now - start) / max(1, end - start) * 3))) }
}
public struct Order: Codable, Equatable { public var id: Int; public var person: String; public var needs: [String: Int]; public var coins, xp: Int; public var readyAt: Double }
public struct Truck: Codable, Equatable { public var end: Double; public var coins, xp: Int; public var drop: String? }
public struct Listing: Codable, Equatable { public var item: String; public var count, price: Int; public var sellAt: Double; public var ad = false; public var sold = false }
public struct Offer: Codable, Equatable { public var item: String; public var count, price: Int; public var seller: String; public var bought = false }
public struct Visitor: Codable, Equatable { public var person, item: String; public var count, coins, xp: Int }
public struct Crate: Codable, Equatable { public var item: String; public var count: Int; public var filled = false }
public struct Boat: Codable, Equatable { public var repaired = false; public var repairEnd: Double?; public var crates: [Crate] = []; public var leaveAt = 0.0, backAt = 0.0 }
public struct Chest: Codable, Equatable { public var x, y: Int }
public struct Helper: Codable, Equatable { public var item: String?; public var count = 0; public var backAt = 0.0, restUntil = 0.0 }
public struct Pet: Codable, Equatable { public var ref: String; public var hungryAt: Double }
public struct Guest: Codable, Equatable { public var person, service: String; public var needs: [String: Int]; public var end: Double? }
public struct Town: Codable, Equatable { public var repaired = false; public var repairEnd: Double?; public var services: [String] = []; public var guests: [Guest] = []; public var trainAt = 0.0; public var reputation = 0
    public var level: Int { min(10, 1 + Int((Double(reputation) / 30).squareRoot())) } }
public struct ContestTask: Codable, Equatable { public var counter: String; public var goal, base, points: Int; public var claimed = false }
public struct Contest: Codable, Equatable { public var week = -1; public var points = 0; public var tasks: [ContestTask] = []; public var claimed = true; public var last: Int? }
public struct Settings: Codable, Equatable { public var sound = true, music = true, haptics = true, notifications = true; public var quietFrom = 22, quietTo = 8; public var showFPS = false }

public struct Farm: Codable, Equatable {
    public var schema = FarmInfo.schema, created = 0.0, clock = 0.0
    public var xp = 0, coins = 0, gems = 0, coupons = 0
    public var items: [String: Int] = [:], siloUp = 0, barnUp = 0, nextID = 1
    public var things: [Thing] = [], zones: [String] = [], cleared: [Int] = []
    public var orders: [Order] = [], truck: Truck?
    public var stall: [Listing?] = [nil, nil, nil], adAt = 0.0
    public var news: [Offer] = [], newsAt = 0.0
    public var visitors: [Visitor] = [], visitorAt = 0.0
    public var boat = Boat(), wheelDay = -1, chests: [Chest] = [], chestAt = 0.0
    public var helper = Helper(), pets: [Pet] = [], town = Town(), contest = Contest()
    public var bait = 5, baitAt = 0.0
    public var counters: [String: Int] = [:], claimed: [String: Int] = [:], mastery: [String: Double] = [:]
    public var tutorial = 0, settings = Settings(), dice = Dice(1)

    public var level: Int { Content.shared.level(xp: xp) }
    public func count(_ i: String) -> Int { items[i] ?? 0 }
    public func has(_ n: [String: Int]) -> Bool { n.allSatisfy { count($0.key) >= $0.value } }
    public func missing(_ n: [String: Int]) -> [String: Int] { n.compactMapValues { $0 }.reduce(into: [:]) { r, e in let m = e.value - count(e.key); if m > 0 { r[e.key] = m } } }
    public var siloCap: Int { Content.shared.rules.storage + siloUp * Content.shared.rules.storageStep }
    public var barnCap: Int { Content.shared.rules.storage + barnUp * Content.shared.rules.storageStep }
    public var siloUsed: Int { items.reduce(0) { $0 + (Content.shared.items[$1.key]?.inSilo == true ? $1.value : 0) } }
    public var barnUsed: Int { items.reduce(0) { $0 + (Content.shared.items[$1.key]?.inSilo == true ? 0 : $1.value) } }
    public func room(for i: String) -> Int { Content.shared.items[i]?.inSilo == true ? siloCap - siloUsed : barnCap - barnUsed }
    public func thing(_ id: Int) -> Thing? { things.first { $0.id == id } }
    public func owns(_ building: String, now: Double) -> Bool { things.contains { $0.kind == "cladire" && $0.ref == building && $0.end <= now } }
    public func stars(_ b: String) -> Int { Content.shared.rules.masteryHours.filter { (mastery[b] ?? 0) >= $0 }.count }
    public func unlocked(_ f: String) -> Bool { level >= Content.shared.feature(f) }
    public func levelProgress() -> Double { let t = Content.shared.levels.xp, l = level; return l >= t.count ? 1 : Double(xp - t[l - 1]) / Double(t[l] - t[l - 1]) }

    /// Teren liber pentru un dreptunghi de celule?
    public func free(x: Int, y: Int, w: Int, h: Int, ignoring: Int? = nil) -> Bool {
        let c = Content.shared
        for i in x..<(x + w) { for j in y..<(y + h) {
            guard c.land.zones.contains(where: { zones.contains($0.id) && i >= $0.x && i < $0.x + $0.w && j >= $0.y && j < $0.y + $0.h }) else { return false }
            if chests.contains(where: { $0.x == i && $0.y == j }) { return false }
        } }
        for (k, o) in c.land.obstacles.enumerated() where o.x >= x && o.x < x + w && o.y >= y && o.y < y + h && !cleared.contains(k) { return false }
        for t in things where t.id != ignoring { let s = t.size; if x < t.x + s.0 && t.x < x + w && y < t.y + s.1 && t.y < y + h { return false } }
        return true
    }
    /// Harta celulelor libere, calculată o singură dată pentru căutări.
    public func openCells() -> [Bool] {
        let c = Content.shared, n = Farm.side; var g = [Bool](repeating: false, count: n * n)
        for z in c.land.zones where zones.contains(z.id) { for i in z.x..<(z.x + z.w) { for j in z.y..<(z.y + z.h) { g[i * n + j] = true } } }
        let gone = Set(cleared); for (k, o) in c.land.obstacles.enumerated() where !gone.contains(k) { g[o.x * n + o.y] = false }
        for k in chests { g[k.x * n + k.y] = false }
        for t in things { let s = t.size; for i in t.x..<(t.x + s.0) { for j in t.y..<(t.y + s.1) { g[i * n + j] = false } } }
        return g
    }
    static let side = 40
    /// Cel mai apropiat loc liber de un punct dat.
    public func spot(w: Int, h: Int, near: (Int, Int)) -> (Int, Int)? {
        let g = openCells(), n = Farm.side; var best: (Int, Int)?, d = Int.max
        for i in 0..<(n - w) { for j in 0..<(n - h) where g[i * n + j] {
            let q = (i - near.0) * (i - near.0) + (j - near.1) * (j - near.1); if q >= d { continue }
            var ok = true; for a in 0..<w where ok { for b in 0..<h where !g[(i + a) * n + j + b] { ok = false; break } }
            if ok { d = q; best = (i, j) }
        } }
        return best
    }
}

public enum FarmEvent: Equatable {
    case got(String, Int, Int?), coins(Int, Int?), xp(Int, Int?), gems(Int), coupons(Int), level(Int), drop(String)
    case planted(Int), harvested(Int), fed(Int, Int), collected(Int, Int), finished(Int), built(Int), moved(Int), removed(Int)
    case truckLeft, truckBack, sold(Int), visitor, boatLeft(Bool), cleared(Int), zone(String), chest(Int), star(String), tutorial(Int), contest(Int), refreshed
}

public enum Refusal: Error, Equatable {
    case siloFull, barnFull, missing([String: Int]), level(Int), coins(Int), gems(Int), coupons(Int), busy, notReady, noRoom, queueFull, collectFirst, limit, invalid
    public var text: String {
        switch self {
        case .siloFull: return "Silozul este plin"
        case .barnFull: return "Hambarul este plin"
        case .missing(let m): return "Lipsesc: " + m.sorted { $0.key < $1.key }.map { "\($0.value) \(Content.shared.name($0.key))" }.joined(separator: ", ")
        case .level(let n): return "Se deschide la nivelul \(n)"
        case .coins(let n): return "Mai ai nevoie de \(n) monede"
        case .gems(let n): return "Mai ai nevoie de \(n) diamante"
        case .coupons(let n): return "Mai ai nevoie de \(n) cupoane"
        case .busy: return "Este ocupat acum"
        case .notReady: return "Nu este gata încă"
        case .noRoom: return "Nu este loc liber pe teren"
        case .queueFull: return "Coada este plină"
        case .collectFirst: return "Strânge întâi produsele gata"
        case .limit: return "Ai atins limita nivelului"
        case .invalid: return "Nu se poate acum"
        }
    }
}
