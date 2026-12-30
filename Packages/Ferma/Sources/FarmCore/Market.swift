import Foundation

public enum Prize: Equatable { case coins(Int), gems(Int), coupons(Int), item(String, Int) }

/// Comenzi, vecini simulați, barcă, sat, întrecere.
extension Engine {
    /// Bunuri pe care ferma le poate face acum: cu rețeta deschisă, clădirea ridicată și ingredientele accesibile.
    public func makeable() -> Set<String> {
        // Rezultatul se schimbă rar: îl păstrăm cât timp nivelul, clădirile și pomii sunt aceiași.
        var key = Hasher(); key.combine(farm.level); for t in farm.things where t.kind != "camp" && t.kind != "decor" { key.combine(t.ref); key.combine(t.kind == "cladire" ? t.end <= farm.clock : t.kind == "pom" ? t.left > 0 : !t.animals.isEmpty) }
        let k = key.finalize(); if k == makeKey { return makeCache }; makeCache = computeMakeable(); makeKey = k; return makeCache
    }
    private func computeMakeable() -> Set<String> {
        var s = Set<String>(); let l = farm.level
        for k in c.cropList where k.level <= l { s.insert(k.item) }
        for t in farm.things { if t.kind == "tarc", !t.animals.isEmpty, let a = c.animals[t.ref] { s.insert(a.product) }; if t.kind == "pom", t.left > 0, let k = c.trees[t.ref] { s.insert(k.item) } }
        if farm.unlocked("pescuit") { s.insert("peste") }
        if farm.unlocked("mina") { s.formUnion(["min_argint", "min_aur", "min_platina"]) }
        let own = Set(farm.things.filter { $0.kind == "cladire" && $0.end <= farm.clock }.map(\.ref)); var grew = true
        while grew { grew = false; for r in c.recipeList where !s.contains(r.item) && r.level <= l && own.contains(r.building) && r.needs.keys.allSatisfy({ s.contains($0) }) { s.insert(r.item); grew = true } }
        return s.filter { c.items[$0]!.kind != "hrana" }
    }
    /// Timpul aproximativ de lucru pentru o bucată, cu tot cu ingrediente.
    func effort(_ i: String) -> Double {
        if let k = c.crops[i] { return k.seconds / 9 }
        if let k = c.animalList.first(where: { $0.product == i }) { return k.seconds / 4 + 120 }
        if let k = c.treeList.first(where: { $0.item == i }) { return k.seconds / 8 }
        if let r = c.recipes[i] { return r.seconds + r.needs.reduce(0) { $0 + effort($1.key) * Double($1.value) * 0.6 } }
        return 1800
    }
    func amount(_ i: String, _ size: Double) -> Int { max(1, min(c.items[i]?.kind == "cultura" ? 12 : 6, Int((size / max(60, effort(i))).rounded()))) }

    func makeOrder(easy: Bool) -> Order {
        let l = Double(farm.level), can = makeable().filter { c.items[$0]!.kind != "minereu" }.sorted()
        var pool = easy ? can.filter { c.crops[$0] != nil } : can; var needs: [String: Int] = [:]
        let kinds = easy ? 1 + farm.dice.int(0...1) : min(3, 1 + farm.dice.int(0...min(2, farm.level / 4)))
        let size = (easy ? 260 : 900 + l * 160) * (0.6 + farm.dice.unit() * 0.9)
        let asked = Set(farm.orders.flatMap { $0.needs.keys })
        for _ in 0..<kinds {
            guard let i = farm.dice.weighted(pool.map { p -> (String, Double) in let n = Double(c.items[p]!.level); return (p, (c.crops[p] == nil ? 1.6 : 0.7) * (farm.count(p) > 0 ? 1.8 : 1) * (asked.contains(p) ? 0.35 : 1) * (0.5 + n / max(1, l))) }) else { break }
            pool.removeAll { $0 == i }; needs[i] = min(amount(i, size / Double(kinds)), max(3, farm.barnCap / 6))
        }
        let value = needs.reduce(0.0) { $0 + Double(c.price($1.key) * $1.value) * (farm.stars(c.recipes[$1.key]?.building ?? "") >= 1 ? 1.1 : 1) }
        let xp = needs.reduce(0.0) { $0 + Double(c.items[$1.key]!.xp * $1.value) * (farm.stars(c.recipes[$1.key]?.building ?? "") >= 2 ? 1.1 : 1) }
        farm.nextID += 1
        return Order(id: farm.nextID, person: farm.dice.pick(c.town.people)!.id, needs: needs, coins: Int(value * (1.7 + farm.dice.unit() * 0.7)) + 4, xp: Int(xp * (0.8 + farm.dice.unit() * 0.4)) + 3, readyAt: 0)
    }
    func orders(_ now: Double) {
        guard farm.unlocked("camion") else { return }; let can = makeable()
        for i in farm.orders.indices where farm.orders[i].readyAt > 0 && farm.orders[i].readyAt <= now { farm.orders[i] = makeOrder(easy: false) }
        while farm.orders.count < c.levels.orders[min(49, farm.level - 1)] { farm.orders.append(makeOrder(easy: false)) }
        // Cel puțin o comandă trebuie să poată fi făcută doar din culturi; restul rămân realizabile.
        let live = farm.orders.indices.filter { farm.orders[$0].readyAt <= now }
        for i in live where !farm.orders[i].needs.keys.allSatisfy({ can.contains($0) }) { farm.orders[i] = makeOrder(easy: true) }
        if let last = live.last, !live.contains(where: { i in farm.has(farm.orders[i].needs) || farm.orders[i].needs.keys.allSatisfy { c.crops[$0] != nil } }) { farm.orders[last] = makeOrder(easy: true) }
    }
    func news(_ now: Double) {
        farm.newsAt = now; let l = farm.level; let goods = c.itemList.filter { $0.level <= l && ["cultura", "produs", "animal", "fruct"].contains($0.kind) }
        farm.news = (0..<6).map { k in
            let seller = farm.dice.pick(c.town.villages)!
            if k == 0 || farm.dice.chance(0.12) { let m = material(); return Offer(item: m, count: 1, price: Int(Double(c.price(m)) * (2.2 + farm.dice.unit() * 1.6)), seller: seller) }
            let i = farm.dice.weighted(goods.map { ($0, farm.count($0.id) == 0 ? 2.0 : 1.0) })!; let n = i.kind == "cultura" ? farm.dice.int(3...10) : farm.dice.int(1...3)
            return Offer(item: i.id, count: n, price: max(1, Int(Double(c.topPrice(i.id, n)) * (0.55 + farm.dice.unit() * 0.45))), seller: seller)
        }
        out.append(.refreshed)
    }
    func visitor() {
        let can = makeable().filter { c.items[$0]!.kind != "minereu" }.sorted(); guard let i = farm.dice.weighted(can.map { ($0, farm.count($0) > 0 ? 3.0 : 1.0) }) else { return }
        let n = c.crops[i] != nil ? farm.dice.int(3...8) : farm.dice.int(1...3)
        farm.visitors.append(Visitor(person: farm.dice.pick(c.town.people)!.id, item: i, count: n, coins: max(1, Int(Double(c.topPrice(i, n)) * (0.6 + farm.dice.unit() * 0.1))), xp: max(1, (c.items[i]!.xp * n) / 3)))
    }
    func chest() {
        guard farm.chests.count < 3 else { return }; let g = farm.openCells(); let cells = g.indices.filter { g[$0] }.map { ($0 / Farm.side, $0 % Farm.side) }
        if let p = farm.dice.pick(cells) { farm.chests.append(Chest(x: p.0, y: p.1)) }
    }
    func boat(_ now: Double) {
        if let e = farm.boat.repairEnd, e <= now { farm.boat.repairEnd = nil; farm.boat.repaired = true; farm.boat.backAt = now }
        guard farm.boat.repaired else { return }
        if !farm.boat.crates.isEmpty, now >= farm.boat.leaveAt { leave(now) }
        if farm.boat.crates.isEmpty, now >= farm.boat.backAt {
            var pool = makeable().filter { c.items[$0]!.kind != "minereu" }.sorted(); let l = Double(farm.level)
            for _ in 0..<3 { guard let i = farm.dice.weighted(pool.map { ($0, 0.3 + Double(c.items[$0]!.level) / l) }) else { break }; pool.removeAll { $0 == i }; let n = amount(i, 2400 + l * 160); farm.boat.crates += Array(repeating: Crate(item: i, count: n), count: 3) }
            farm.boat.leaveAt = now + c.rules.boatSeconds
        }
    }
    func leave(_ now: Double) {
        let full = farm.boat.crates.allSatisfy(\.filled); if full { bump("barci", 1); gainCoins(200 + farm.level * 45, nil); farm.coupons += 3; out.append(.coupons(3)); let m = material(); give(m, 1, nil, force: true); out.append(.drop(m)); gainXP(farm.level * 6, nil) }
        farm.boat.crates = []; farm.boat.backAt = now + c.rules.boatRest; out.append(.boatLeft(full))
    }
    func helper(_ now: Double) { if let i = farm.helper.item, farm.helper.backAt <= now, farm.room(for: i) >= farm.helper.count { let n = farm.helper.count; farm.helper = Helper(item: nil, count: 0, backAt: 0, restUntil: max(now, farm.helper.backAt + c.rules.helperRest)); give(i, n, nil) } }
    func town(_ now: Double) {
        if let e = farm.town.repairEnd, e <= now { farm.town.repairEnd = nil; farm.town.repaired = true; farm.town.trainAt = now }
        guard farm.town.repaired, !farm.town.services.isEmpty, now >= farm.town.trainAt else { return }; farm.town.trainAt = now + 3 * 3600; let can = makeable()
        for _ in 0..<(2 + farm.town.level / 2) where farm.town.guests.count < 8 {
            guard let id = farm.dice.pick(farm.town.services), let s = c.town.services.first(where: { $0.id == id }) else { continue }; let g = s.goods.filter { can.contains($0) }; guard let a = farm.dice.pick(g.isEmpty ? ["grau"] : g) else { continue }
            farm.town.guests.append(Guest(person: farm.dice.pick(c.town.people)!.id, service: id, needs: [a: farm.dice.int(1...2)], end: nil))
        }
    }
    // Întrecerea satelor: o săptămână, 5 sarcini, trei sate simulate.
    static let taskKinds: [(String, Int, String)] = [("recoltat", 40, "Recoltează"), ("colectat", 12, "Strânge de la animale"), ("produs", 8, "Produ bunuri"), ("livrat", 6, "Livrează comenzi"), ("servit", 5, "Servește vizitatori"), ("vandut", 15, "Vinde la tarabă")]
    public static func taskName(_ k: String) -> String { taskKinds.first { $0.0 == k }?.2 ?? k }
    public func taskProgress(_ n: Int) -> Int { let t = farm.contest.tasks[n]; return max(0, (farm.counters[t.counter] ?? 0) - t.base) }
    public func rivals(_ now: Double) -> [(String, Int)] {
        let w = Double(farm.contest.week), part = max(0, min(1, now / 604800 - w)); return c.town.villages.dropFirst().enumerated().map { k, n in var d = Dice(UInt64(bitPattern: Int64(farm.contest.week)) &* 31 &+ UInt64(k)); return (n, Int(part * Double(d.int(120...460)) / 20) * 20) }
    }
    func contest(_ now: Double) {
        guard farm.unlocked("intrecere") else { return }; let w = Int(now / 604800); guard w != farm.contest.week else { return }
        var last = farm.contest.last; if farm.contest.week >= 0, farm.contest.points > 0 { last = 1 + rivals(Double(farm.contest.week + 1) * 604800).filter { $0.1 > farm.contest.points }.count }
        var kinds = Engine.taskKinds; var tasks: [ContestTask] = []
        for _ in 0..<5 { let k = kinds.remove(at: Int(farm.dice.next() % UInt64(kinds.count))), m = farm.dice.int(1...3); tasks.append(ContestTask(counter: k.0, goal: k.1 * m * (1 + farm.level / 25), base: farm.counters[k.0] ?? 0, points: [60, 90, 130][m - 1])) }
        farm.contest = Contest(week: w, points: 0, tasks: tasks, claimed: false, last: last)
    }
    public static func wheel(level: Int, day: Int) -> [Prize] {
        var d = Dice(UInt64(bitPattern: Int64(day)) &* 977); let c = Content.shared, r = c.rules
        let crop = c.cropList.filter { $0.level <= level }.map(\.item)
        return [.coins(30 + level * 15), .item(d.pick(r.siloMaterials)!, 1), .gems(2), .item(d.pick(crop) ?? "grau", 5), .coins(80 + level * 30), .item(d.pick(r.barnMaterials)!, 1), .item(d.pick(["topor", "tarnacop", "galeata", "dinamita"])!, 1), .coupons(2)]
    }
    func prize(_ p: Prize) { switch p { case .coins(let n): gainCoins(n, nil); case .gems(let n): farm.gems += n; out.append(.gems(n)); case .coupons(let n): farm.coupons += n; out.append(.coupons(n)); case .item(let i, let n): give(i, n, nil, force: true) } }
}
