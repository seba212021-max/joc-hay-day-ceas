import Foundation

/// Un jucător simulat: folosit de simulatorul de economie, de teste și de testul automat de pe ceas.
public struct Bot {
    public var actions = 0, blocked = 0, made: [String: Int] = [:]
    public init() {}
    @discardableResult mutating func go(_ e: Engine, _ a: Action, _ now: Double) -> Bool { if case .success = e.apply(a, now: now) { actions += 1; return true }; return false }

    /// O vizită: strânge, hrănește, produce, livrează, vinde, construiește, plantează. Întoarce câte acțiuni utile au fost.
    @discardableResult public mutating func visit(_ e: Engine, now: Double, day: Int) -> Int {
        let was = actions; let c = e.c; e.advance(now)
        for _ in 0..<3 {
            for t in e.farm.things {
                switch t.kind {
                case "camp": if t.crop != nil && t.end <= now { if !go(e, .harvest(t.id), now) { sellSurplus(e, now, silo: true); go(e, .harvest(t.id), now) } }
                case "tarc": for i in t.animals.indices where t.animals[i].ready(now) { if !go(e, .collect(t.id, i), now) { sellSurplus(e, now, silo: false); if !go(e, .collect(t.id, i), now) { break } } }
                case "cladire": for _ in t.ready { if !go(e, .take(t.id), now) { sellSurplus(e, now, silo: false); if !go(e, .take(t.id), now) { break } } }
                case "pom": if t.left > 0 { go(e, .harvestTree(t.id), now) } else { if e.farm.count("ferastrau") == 0 { go(e, .buyTool("ferastrau"), now) }; go(e, .cutTree(t.id), now) }
                default: break }
            }
            feed(e, now); produce(e, now); plant(e, now); deliver(e, now)
        }
        while !e.farm.chests.isEmpty { if !go(e, .openChest(0), now) { break } }
        for i in e.farm.visitors.indices.reversed() { if !go(e, .serve(i), now) { go(e, .refuse(i), now) } }
        for i in e.farm.stall.indices { if e.farm.stall[i]?.sold == true { go(e, .cash(i), now) } }
        for i in e.farm.boat.crates.indices.reversed() where i < e.farm.boat.crates.count { go(e, .fillCrate(i), now) }
        if day > e.farm.wheelDay { go(e, .spin(day), now) }
        for a in c.achievements { while go(e, .claim(a.id), now) {} }
        grow(e, now); sellStall(e, now)
        if e.farm.siloUsed * 10 > e.farm.siloCap * 9 { sellSurplus(e, now, silo: true) }; if e.farm.barnUsed * 10 > e.farm.barnCap * 9 { sellSurplus(e, now, silo: false) }
        for t in ["lopata", "dinamita", "butoi"] { while e.farm.count(t) > 0 && go(e, .mine(t), now) {} }
        while e.farm.bait > 0 && go(e, .fish(0.8), now) {}
        for i in e.farm.pets.indices { go(e, .feedPet(i), now) }
        for i in e.farm.contest.tasks.indices { go(e, .claimTask(i), now) }; go(e, .claimContest, now)
        for i in e.farm.town.guests.indices.reversed() { go(e, .farewell(i), now) }; for i in e.farm.town.guests.indices { go(e, .welcome(i), now) }
        produce(e, now); plant(e, now)
        return actions - was
    }
    mutating func feed(_ e: Engine, _ now: Double) {
        for t in e.farm.things where t.kind == "tarc" { for i in t.animals.indices where t.animals[i].hungry() { if !go(e, .feed(t.id, i), now) { break } } }
    }
    /// Ce lipsește pentru comenzi, barcă și hrană, în ordinea utilității.
    mutating func produce(_ e: Engine, _ now: Double) {
        let f = e.farm; var want: [String: Int] = [:]
        func add(_ n: [String: Int], _ d: Int) { for (k, v) in n { want[k, default: 0] += v; if d < 4, let r = e.c.recipes[k] { let m = max(0, v - f.count(k)); if m > 0 { add(r.needs.mapValues { $0 * m }, d + 1) } } } }
        for o in f.orders { add(o.needs, 0) }; for k in f.boat.crates where !k.filled { add([k.item: k.count], 0) }
        for t in f.things where t.kind == "cladire" && t.end <= now {
            var free = t.slots - t.queue.count
            let rs = e.c.recipeList.filter { $0.building == t.ref && $0.level <= f.level }.sorted { a, b in score(a) > score(b) }
            func score(_ r: Recipe) -> Double {
                let have = f.count(r.item) + t.queue.filter { $0.item == r.item }.count
                if r.building == "moara" { let animals = f.things.filter { $0.kind == "tarc" && e.c.animals[$0.ref]?.feed == r.item }.reduce(0) { $0 + $1.animals.count }; return Double(animals * 2 - have) }
                return Double((want[r.item] ?? 0) - have) * 5 + Double(3 - have) + Double(r.level) / 10
            }
            for r in rs where free > 0 { if score(r) <= 0 { continue }; if go(e, .enqueue(t.id, r.item), now) { free -= 1; made[r.item, default: 0] += 1 } }
        }
    }
    mutating func plant(_ e: Engine, _ now: Double) {
        let l = e.farm.level; var want: [String: Int] = [:]
        for o in e.farm.orders { for (k, v) in o.needs { if e.c.crops[k] != nil { want[k, default: 0] += v }; if let r = e.c.recipes[k] { for (q, w) in r.needs where e.c.crops[q] != nil { want[q, default: 0] += w * v } } } }
        for t in e.farm.things where t.kind == "camp" && t.crop == nil {
            let g = Dictionary(grouping: e.farm.things.compactMap { $0.kind == "camp" ? $0.crop : nil }) { $0 }.mapValues { $0.count * 2 }
            let k = e.c.cropList.filter { $0.level <= l }.max { a, b in need(a) < need(b) }!
            func need(_ k: CropInfo) -> Double { Double((want[k.item] ?? 0) + (k.level < 8 ? 9 : 6) - e.farm.count(k.item) - (g[k.item] ?? 0)) }
            if e.farm.count(k.item) == 0 { go(e, .buySeed(k.item), now) }
            if !go(e, .plant(t.id, k.item), now) { if e.farm.count("grau") == 0 { go(e, .buySeed("grau"), now) }; if !go(e, .plant(t.id, "grau"), now) { blocked += 1 } }
        }
    }
    mutating func deliver(_ e: Engine, _ now: Double) {
        for o in e.farm.orders.sorted(by: { $0.xp > $1.xp }) where o.readyAt <= now { if go(e, .deliver(o.id), now) { return } }
    }
    mutating func sellSurplus(_ e: Engine, _ now: Double, silo: Bool) {
        // Păstrează din fiecare atât cât încape: cu cât sunt mai multe feluri, cu atât mai puțin din fiecare.
        let kinds = max(1, e.farm.items.keys.filter { e.c.items[$0]?.inSilo == silo }.count), keep = silo ? min(12, max(4, e.farm.siloCap / kinds * 2 / 3)) : min(5, max(1, e.farm.barnCap / kinds / 2))
        for (k, n) in e.farm.items.sorted(by: { $0.key < $1.key }) where n > keep { guard let i = e.c.items[k], i.inSilo == silo, i.kind != "material", i.kind != "unealta" || n > 8 else { continue }; go(e, .quickSell(k, n - keep), now) }
    }
    mutating func sellStall(_ e: Engine, _ now: Double) {
        for s in e.farm.stall.indices where e.farm.stall[s] == nil {
            guard let k = e.farm.items.filter({ i in e.c.items[i.key].map { ["cultura", "produs", "animal", "fruct"].contains($0.kind) && i.value > ($0.inSilo ? 14 : 4) } ?? false }).max(by: { e.c.price($0.key) * $0.value < e.c.price($1.key) * $1.value }) else { return }
            let n = min(10, k.value - (e.c.items[k.key]!.inSilo ? 10 : 3)); go(e, .post(s, k.key, n, max(1, e.c.topPrice(k.key, n) * 7 / 10)), now)
        }
    }
    mutating func grow(_ e: Engine, _ now: Double) {
        for t in ["topor", "tarnacop", "galeata"] where e.farm.count(t) == 0 && e.farm.coins > 900 { go(e, .buyTool(t), now) }
        for b in e.c.buildingList where e.farm.level >= b.level { go(e, .build("cladire", b.id, nil, nil), now) }
        for z in e.c.land.zones where e.farm.level >= z.level { go(e, .expand(z.id), now) }
        for (k, o) in e.c.land.obstacles.enumerated() where e.farm.zones.contains(o.zone) && !e.farm.cleared.contains(k) { go(e, .clear(k), now) }
        while go(e, .build("camp", "", nil, nil), now) {}
        for t in e.farm.things where t.kind == "tarc" { while e.farm.coins > 40, go(e, .buyAnimal(t.id), now) {} }
        for a in e.c.animalList { go(e, .build("tarc", a.id, nil, nil), now) }; for t in e.c.treeList { go(e, .build("pom", t.id, nil, nil), now) }
        while go(e, .upgradeSilo, now) {}; while go(e, .upgradeBarn, now) {}
        go(e, .repairBoat, now); go(e, .repairStation, now); for s in e.c.town.services { go(e, .openService(s.id), now) }
        for p in e.c.petList { go(e, .buyPet(p.id), now) }
        if e.farm.gems > 14, let t = e.farm.things.filter({ $0.kind == "cladire" }).min(by: { $0.slots < $1.slots }) { go(e, .addSlot(t.id), now) }
        if e.farm.coins > 4 * e.stallSlotCost { go(e, .addStallSlot, now) }
        // Cumpără din ziar materialele care blochează o extindere.
        for (i, o) in e.farm.news.enumerated() where !o.bought && e.c.items[o.item]?.kind == "material" && e.farm.coins > o.price * 3 { go(e, .buyOffer(i), now) }
    }
}
