import Foundation

public enum Action: Equatable {
    case plant(Int, String), harvest(Int), buySeed(String), harvestTree(Int), cutTree(Int)
    case feed(Int, Int), collect(Int, Int), buyAnimal(Int)
    case enqueue(Int, String), take(Int), addSlot(Int), speedJob(Int), speedField(Int), speedAnimal(Int, Int), speedBuild(Int)
    case build(String, String, Int?, Int?), move(Int, Int, Int), sellThing(Int)
    case deliver(Int), discard(Int), quickSell(String, Int)
    case post(Int, String, Int, Int), advertise(Int), cash(Int), withdraw(Int), addStallSlot
    case buyOffer(Int), serve(Int), refuse(Int)
    case repairBoat, fillCrate(Int), sendBoat, spin(Int), openChest(Int), hire(String)
    case upgradeSilo, upgradeBarn, expand(String), clear(Int)
    case mine(String), fish(Double), buyTool(String)
    case repairStation, openService(String), welcome(Int), farewell(Int)
    case claim(String), claimTask(Int), claimContest, buyPet(String), feedPet(Int), settings(Settings)
}

/// Regulile jocului. Primește acțiuni și timpul curent, întoarce evenimente. Nu știe nimic despre ecran.
public final class Engine {
    public internal(set) var farm: Farm
    let c = Content.shared
    var out: [FarmEvent] = [], makeKey = 0, makeCache = Set<String>()
    public init(_ f: Farm) { farm = f }

    public static func newFarm(now: Double, seed: UInt64) -> Farm {
        let c = Content.shared; var f = Farm(); f.created = now; f.clock = now; f.dice = Dice(seed); f.coins = c.rules.startCoins; f.gems = c.rules.startGems; f.items = c.rules.startItems
        f.zones = c.land.zones.filter { $0.level <= 1 }.map(\.id)
        for s in c.land.start {
            let p = s.kind.split(separator: ":").map(String.init); var t = Thing(id: f.nextID, kind: p[0], ref: p.count > 1 ? p[1] : "", x: s.x, y: s.y); f.nextID += 1
            if t.kind == "camp" { t.crop = "grau"; t.start = now - 120; t.end = now }
            if t.kind == "tarc" { t.animals = Array(repeating: Animal(), count: 3) }
            if t.kind == "cladire" { t.slots = c.buildings[t.ref]!.slots }
            f.things.append(t)
        }
        f.visitorAt = now + 900; f.chestAt = now + 1800; f.baitAt = now
        return f
    }

    // MARK: timp

    /// Aduce ferma la momentul `now`. Dacă ceasul a fost dat înapoi, mută toate timerele, ca timpul rămas să fie același.
    @discardableResult public func advance(_ now: Double) -> [FarmEvent] {
        out = []; tick(now); return out
    }
    func tick(_ now: Double) {
        if now < farm.clock { shift(now - farm.clock) }
        farm.clock = now
        for i in farm.things.indices where farm.things[i].kind == "cladire" {
            while let j = farm.things[i].queue.first, j.end <= now {
                farm.things[i].queue.removeFirst(); farm.things[i].ready.append(contentsOf: Array(repeating: j.item, count: c.recipes[j.item]?.count ?? 1)); out.append(.finished(farm.things[i].id))
                let b = farm.things[i].ref, was = farm.stars(b); farm.mastery[b, default: 0] += (j.end - j.start) / 3600
                if farm.stars(b) > was { bump("stele", 1); out.append(.star(b)) }
            }
        }
        if let t = farm.truck, t.end <= now { farm.truck = nil; gainCoins(t.coins, nil); gainXP(t.xp, nil); if let d = t.drop { give(d, 1, nil, force: true); out.append(.drop(d)) }; out.append(.truckBack) }
        for i in farm.stall.indices { if let l = farm.stall[i], !l.sold, l.sellAt <= now { farm.stall[i]!.sold = true; out.append(.sold(i)) } }
        orders(now)
        if farm.unlocked("ziar"), now - farm.newsAt >= c.rules.newspaperSeconds || farm.news.isEmpty { news(now) }
        if farm.unlocked("vizitatori"), now >= farm.visitorAt { if farm.visitors.count < 3 { visitor(); out.append(.visitor) }; farm.visitorAt = now + c.rules.visitorSeconds * (0.7 + farm.dice.unit() * 0.6) }
        if farm.unlocked("cufere"), now >= farm.chestAt { chest(); farm.chestAt = now + c.rules.chestSeconds * (0.7 + farm.dice.unit() * 0.6) }
        while farm.bait < 5 && now - farm.baitAt >= 1800 { farm.bait += 1; farm.baitAt += 1800 }; if farm.bait >= 5 { farm.baitAt = now }
        boat(now); helper(now); town(now); contest(now)
    }
    private func shift(_ d: Double) {
        func m(_ v: inout Double) { if v != 0 { v += d } }
        for i in farm.things.indices {
            m(&farm.things[i].start); m(&farm.things[i].end)
            for k in farm.things[i].queue.indices { farm.things[i].queue[k].start += d; farm.things[i].queue[k].end += d }
            for k in farm.things[i].animals.indices { m(&farm.things[i].animals[k].start); if farm.things[i].animals[k].end != nil { farm.things[i].animals[k].end! += d } }
        }
        for i in farm.orders.indices { m(&farm.orders[i].readyAt) }
        if farm.truck != nil { farm.truck!.end += d }
        for i in farm.stall.indices where farm.stall[i] != nil { farm.stall[i]!.sellAt += d }
        m(&farm.adAt); m(&farm.newsAt); m(&farm.visitorAt); m(&farm.boat.leaveAt); m(&farm.boat.backAt); if farm.boat.repairEnd != nil { farm.boat.repairEnd! += d }
        m(&farm.chestAt); m(&farm.helper.backAt); m(&farm.helper.restUntil); m(&farm.baitAt); m(&farm.town.trainAt); if farm.town.repairEnd != nil { farm.town.repairEnd! += d }
        for i in farm.pets.indices { m(&farm.pets[i].hungryAt) }
        for i in farm.town.guests.indices where farm.town.guests[i].end != nil { farm.town.guests[i].end! += d }
    }

    // MARK: ajutoare

    func bump(_ k: String, _ n: Int) { farm.counters[k, default: 0] += n }
    func gainCoins(_ n: Int, _ at: Int?) { guard n > 0 else { return }; farm.coins += n; bump("castigat", n); out.append(.coins(n, at)) }
    func gainXP(_ n: Int, _ at: Int?) {
        guard n > 0 else { return }; let was = farm.level; farm.xp += n; out.append(.xp(n, at))
        if farm.level > was { for l in (was + 1)...farm.level { farm.gems += 2 + (l % 5 == 0 ? 3 : 0); if l >= 8 { farm.coupons += 1 + l / 10 }; for t in ["topor", "tarnacop", "galeata", "lopata"] where l >= 5 { farm.items[t, default: 0] += t == "topor" ? 2 : 1 }
            for m in c.rules.landMaterials where l >= 5 { farm.items[m, default: 0] += 1 }; out.append(.level(l)) } }
    }
    /// Adaugă în depozit. Răsplățile (`force`) intră și peste capacitate, ca să nu se piardă niciodată.
    func give(_ i: String, _ n: Int, _ at: Int?, force: Bool = false) { farm.items[i, default: 0] += n; out.append(.got(i, n, at)) }
    func room(_ i: String, _ n: Int) throws { if farm.room(for: i) < n { throw c.items[i]?.inSilo == true ? Refusal.siloFull : .barnFull } }
    func use(_ n: [String: Int]) throws { let m = farm.missing(n); if !m.isEmpty { throw Refusal.missing(m) }; for (k, v) in n { farm.items[k]! -= v; if farm.items[k] == 0 { farm.items[k] = nil } } }
    func pay(_ n: Int) throws { if farm.coins < n { throw Refusal.coins(n - farm.coins) }; farm.coins -= n }
    func payGems(_ n: Int) throws { if farm.gems < n { throw Refusal.gems(n - farm.gems) }; farm.gems -= n }
    func need(_ l: Int) throws { if farm.level < l { throw Refusal.level(l) } }
    func index(_ id: Int, _ kind: String) throws -> Int { guard let i = farm.things.firstIndex(where: { $0.id == id && $0.kind == kind }) else { throw Refusal.invalid }; return i }
    /// Câte produse gata pot aștepta în fața unei clădiri înainte să nu mai primească de lucru.
    public static let readyLimit = 9
    var pace: Double { farm.tutorial < Engine.tutorialEnd ? c.rules.tutorialSpeed : 1 }
    public static let tutorialEnd = 5
    public func gemCost(_ left: Double) -> Int { left <= 0 ? 0 : max(1, Int((left / c.rules.gemSeconds).squareRoot().rounded(.up))) }
    public func seedPrice(_ crop: String) -> Int { c.price(crop) * c.rules.seedPriceFactor }
    /// Alege un material, favorizând discret ce lipsește jucătorului.
    func material(land: Bool = true) -> String {
        let r = c.rules; var a: [(String, Double)] = []
        for g in [r.siloMaterials, r.barnMaterials] + (land && farm.unlocked("extindere") ? [r.landMaterials] : []) { let top = g.map { farm.count($0) }.max() ?? 0; for m in g { a.append((m, 1 + Double(top - farm.count(m)) * 0.8)) } }
        return farm.dice.weighted(a)!
    }
    func maybeDrop(_ p: Double) { if farm.level >= 3, farm.dice.chance(p) { let m = material(); give(m, 1, nil, force: true); out.append(.drop(m)) } }
    func advanceTutorial(_ s: Int) { if farm.tutorial == s { farm.tutorial += 1; if farm.tutorial == Engine.tutorialEnd { farm.coins += 40; farm.gems += 3; out.append(.coins(40, nil)) }; out.append(.tutorial(farm.tutorial)) } }

    // MARK: acțiuni

    @discardableResult public func apply(_ a: Action, now: Double) -> Result<[FarmEvent], Refusal> {
        out = []; tick(now); let before = farm
        do { try run(a, farm.clock); return .success(out) } catch let r as Refusal { farm = before; return .failure(r) } catch { farm = before; return .failure(.invalid) }
    }
    private func run(_ a: Action, _ now: Double) throws {
        let r = c.rules
        switch a {
        case .plant(let id, let crop):
            let i = try index(id, "camp"); guard farm.things[i].crop == nil else { throw Refusal.busy }; guard let k = c.crops[crop] else { throw Refusal.invalid }
            try need(k.level); try use([crop: 1]); farm.things[i].crop = crop; farm.things[i].start = now; farm.things[i].end = now + k.seconds * pace; out.append(.planted(id))
            if farm.tutorial == 1, !farm.things.contains(where: { $0.kind == "camp" && $0.crop == nil }) || farm.count("grau") < 4 { advanceTutorial(1) }
        case .harvest(let id):
            let i = try index(id, "camp"); guard let crop = farm.things[i].crop, let k = c.crops[crop] else { throw Refusal.invalid }; guard farm.things[i].end <= now else { throw Refusal.notReady }
            try room(crop, 2); farm.things[i].crop = nil; give(crop, 2, id); bump("recoltat", 1); out.append(.harvested(id)); gainXP(k.xp, id); maybeDrop(r.dropHarvest)
            if farm.tutorial == 0, !farm.things.contains(where: { $0.kind == "camp" && $0.crop != nil }) { advanceTutorial(0) }
        case .buySeed(let crop):
            guard let k = c.crops[crop], farm.count(crop) == 0 else { throw Refusal.invalid }; try need(k.level); try room(crop, 1)
            // Grâul este gratuit când nu mai ai nimic: ferma nu se poate bloca niciodată.
            if crop == "grau" && farm.coins < seedPrice(crop) { give(crop, 1, nil) } else { try pay(seedPrice(crop)); give(crop, 1, nil) }
        case .harvestTree(let id):
            let i = try index(id, "pom"); let k = c.trees[farm.things[i].ref]!; guard farm.things[i].left > 0 else { throw Refusal.invalid }; guard farm.things[i].end <= now else { throw Refusal.notReady }
            try room(k.item, k.fruits); give(k.item, k.fruits, id); bump("recoltat", k.fruits); farm.things[i].left -= 1; farm.things[i].start = now; farm.things[i].end = now + k.seconds; out.append(.harvested(id)); gainXP(k.xp, id); maybeDrop(r.dropHarvest * 2)
        case .cutTree(let id):
            let i = try index(id, "pom"); guard farm.things[i].left == 0 else { throw Refusal.busy }; try use(["ferastrau": 1]); farm.things.remove(at: i); out.append(.removed(id)); gainXP(8, nil)
        case .feed(let id, let n):
            let i = try index(id, "tarc"); let k = c.animals[farm.things[i].ref]!; guard farm.things[i].animals.indices.contains(n) else { throw Refusal.invalid }; guard farm.things[i].animals[n].hungry() else { throw Refusal.busy }
            try use([k.feed: 1]); farm.things[i].animals[n] = Animal(start: now, end: now + k.seconds * pace); out.append(.fed(id, n))
            if farm.tutorial == 3, !farm.things[i].animals.contains(where: { $0.hungry() }) { advanceTutorial(3) }
        case .collect(let id, let n):
            let i = try index(id, "tarc"); let k = c.animals[farm.things[i].ref]!; guard farm.things[i].animals.indices.contains(n) else { throw Refusal.invalid }; guard farm.things[i].animals[n].ready(now) else { throw Refusal.notReady }
            try room(k.product, 1); farm.things[i].animals[n] = Animal(); give(k.product, 1, id); bump("colectat", 1); out.append(.collected(id, n)); gainXP(k.xp, id); maybeDrop(r.dropAnimal); advanceTutorial(4)
        case .buyAnimal(let id):
            let i = try index(id, "tarc"); let k = c.animals[farm.things[i].ref]!; guard farm.things[i].animals.count < k.capacity else { throw Refusal.limit }; try pay(k.cost); farm.things[i].animals.append(Animal())
        case .enqueue(let id, let item):
            let i = try index(id, "cladire"); guard farm.things[i].end <= now else { throw Refusal.busy }; guard let k = c.recipes[item], k.building == farm.things[i].ref else { throw Refusal.invalid }
            try need(k.level); guard farm.things[i].queue.count < farm.things[i].slots else { throw Refusal.queueFull }; guard farm.things[i].ready.count < Engine.readyLimit else { throw Refusal.collectFirst }; try use(k.needs)
            let s = max(now, farm.things[i].queue.last?.end ?? now); farm.things[i].queue.append(Job(item: item, start: s, end: s + duration(k))); advanceTutorial(2)
        case .take(let id):
            let i = try index(id, "cladire"); guard let item = farm.things[i].ready.first else { throw Refusal.notReady }; try room(item, 1); farm.things[i].ready.removeFirst(); give(item, 1, id); bump("produs", 1); gainXP(c.recipes[item]?.xp ?? 1, id)
        case .addSlot(let id):
            let i = try index(id, "cladire"); guard farm.things[i].slots < c.buildings[farm.things[i].ref]!.maxSlots else { throw Refusal.limit }; try payGems(slotCost(farm.things[i])); farm.things[i].slots += 1
        case .speedJob(let id):
            let i = try index(id, "cladire"); guard let j = farm.things[i].queue.first else { throw Refusal.invalid }; let left = j.end - now; try payGems(gemCost(left))
            for k in farm.things[i].queue.indices { if k > 0 { farm.things[i].queue[k].start -= left }; farm.things[i].queue[k].end -= left }; tick(now)
        case .speedField(let id):
            guard let i = farm.things.firstIndex(where: { $0.id == id && ($0.kind == "pom" || $0.crop != nil) }), farm.things[i].end > now else { throw Refusal.invalid }; try payGems(gemCost(farm.things[i].end - now)); farm.things[i].end = now
        case .speedAnimal(let id, let n):
            let i = try index(id, "tarc"); guard farm.things[i].animals.indices.contains(n), let e = farm.things[i].animals[n].end, e > now else { throw Refusal.invalid }; try payGems(gemCost(e - now)); farm.things[i].animals[n].end = now
        case .speedBuild(let id):
            let i = try index(id, "cladire"); guard farm.things[i].end > now else { throw Refusal.invalid }; try payGems(gemCost(farm.things[i].end - now)); farm.things[i].end = now; out.append(.built(id))
        case .build(let kind, let ref, let x, let y): try build(kind, ref, x, y, now)
        case .move(let id, let x, let y):
            guard let i = farm.things.firstIndex(where: { $0.id == id }) else { throw Refusal.invalid }; let s = farm.things[i].size; guard farm.free(x: x, y: y, w: s.0, h: s.1, ignoring: id) else { throw Refusal.noRoom }
            farm.things[i].x = x; farm.things[i].y = y; out.append(.moved(id))
        case .sellThing(let id):
            guard let i = farm.things.firstIndex(where: { $0.id == id && $0.kind == "decor" }) else { throw Refusal.invalid }; let d = c.decor[farm.things[i].ref]!; farm.things.remove(at: i); farm.coins += d.coins / 2; farm.coupons += d.coupons / 2; out.append(.removed(id))
        case .deliver(let id):
            guard farm.truck == nil else { throw Refusal.busy }; guard let i = farm.orders.firstIndex(where: { $0.id == id }), farm.orders[i].readyAt <= now else { throw Refusal.invalid }
            let o = farm.orders[i]; try use(o.needs); bump("livrat", 1); farm.truck = Truck(end: now + 12, coins: o.coins, xp: o.xp, drop: farm.dice.chance(r.dropTruck) ? material() : nil); farm.orders.remove(at: i); out.append(.truckLeft)
        case .discard(let id):
            guard let i = farm.orders.firstIndex(where: { $0.id == id }), farm.orders[i].readyAt <= now else { throw Refusal.invalid }; farm.orders[i].readyAt = now + Double(min(30, 5 + farm.level)) * 60
        case .quickSell(let item, let n):
            guard n > 0, let k = c.items[item] else { throw Refusal.invalid }; try use([item: n]); gainCoins(max(1, Int(Double(k.price * n) * 0.7)), nil)
        case .post(let s, let item, let n, let price):
            guard farm.unlocked("taraba") else { throw Refusal.level(c.feature("taraba")) }
            guard farm.stall.indices.contains(s), farm.stall[s] == nil, (1...10).contains(n), c.items[item] != nil, price >= 1, price <= c.topPrice(item, n) else { throw Refusal.invalid }; try use([item: n])
            farm.stall[s] = Listing(item: item, count: n, price: price, sellAt: now + sellTime(item, n, price))
        case .advertise(let s):
            guard farm.stall.indices.contains(s), let l = farm.stall[s], !l.sold, !l.ad else { throw Refusal.invalid }; guard now >= farm.adAt else { throw Refusal.notReady }
            farm.adAt = now + r.adSeconds; farm.stall[s]!.ad = true; farm.stall[s]!.sellAt = now + (l.sellAt - now) * 0.25
        case .cash(let s):
            guard farm.stall.indices.contains(s), let l = farm.stall[s], l.sold else { throw Refusal.notReady }; farm.stall[s] = nil; bump("vandut", l.count); gainCoins(l.price, nil)
        case .withdraw(let s):
            guard farm.stall.indices.contains(s), let l = farm.stall[s], !l.sold else { throw Refusal.invalid }; try room(l.item, l.count); farm.stall[s] = nil; give(l.item, l.count, nil)
        case .addStallSlot: guard farm.stall.count < 12 else { throw Refusal.limit }; try pay(stallSlotCost); farm.stall.append(nil)
        case .buyOffer(let n):
            guard farm.news.indices.contains(n), !farm.news[n].bought else { throw Refusal.invalid }; let o = farm.news[n]; try room(o.item, o.count); try pay(o.price); farm.news[n].bought = true; give(o.item, o.count, nil)
        case .serve(let n):
            guard farm.visitors.indices.contains(n) else { throw Refusal.invalid }; let v = farm.visitors[n]; try use([v.item: v.count]); farm.visitors.remove(at: n); bump("servit", 1); gainCoins(v.coins, nil); gainXP(v.xp, nil)
        case .refuse(let n): guard farm.visitors.indices.contains(n) else { throw Refusal.invalid }; farm.visitors.remove(at: n)
        case .repairBoat: try need(c.feature("barca")); guard !farm.boat.repaired, farm.boat.repairEnd == nil else { throw Refusal.invalid }; try pay(3500); farm.boat.repairEnd = now + 6 * 3600
        case .fillCrate(let n):
            guard farm.boat.crates.indices.contains(n), !farm.boat.crates[n].filled else { throw Refusal.invalid }; let k = farm.boat.crates[n]; try use([k.item: k.count]); farm.boat.crates[n].filled = true
            gainCoins(Int(Double(c.price(k.item) * k.count) * 2.2), nil); gainXP(Int(Double((c.items[k.item]?.xp ?? 1) * k.count) * 0.8) + 2, nil); if farm.boat.crates.allSatisfy(\.filled) { leave(now) }
        case .sendBoat: guard !farm.boat.crates.isEmpty else { throw Refusal.invalid }; leave(now)
        case .spin(let day):
            try need(c.feature("roata")); guard day > farm.wheelDay else { throw Refusal.notReady }; farm.wheelDay = day; let p = Engine.wheel(level: farm.level, day: day), w = Int(farm.dice.next() % UInt64(p.count)); prize(p[w]); out.append(.chest(w))
        case .openChest(let n):
            guard farm.chests.indices.contains(n) else { throw Refusal.invalid }; farm.chests.remove(at: n)
            switch farm.dice.int(0...9) { case 0...4: give(material(), 1, nil, force: true); case 5, 6: gainCoins(10 + farm.level * 12, nil); case 7: farm.gems += 1; out.append(.gems(1)); case 8: farm.coupons += 1; out.append(.coupons(1)); default: give(farm.dice.pick(["topor", "tarnacop", "galeata", "ferastrau", "lopata", "dinamita"])!, 1, nil, force: true) }
        case .hire(let item):
            try need(c.feature("ajutor")); guard farm.helper.item == nil else { throw Refusal.busy }; guard now >= farm.helper.restUntil else { throw Refusal.notReady }; guard let k = c.items[item], k.level <= farm.level, ["cultura", "produs", "animal", "fruct"].contains(k.kind) else { throw Refusal.invalid }
            let n = k.kind == "cultura" ? 5 : 2; try pay(helperCost(item)); farm.helper = Helper(item: item, count: n, backAt: now + 180, restUntil: 0)
        case .upgradeSilo: try use(Dictionary(uniqueKeysWithValues: r.siloMaterials.map { ($0, farm.siloUp + 1) })); farm.siloUp += 1; gainXP(10 + farm.siloUp * 5, nil)
        case .upgradeBarn: try use(Dictionary(uniqueKeysWithValues: r.barnMaterials.map { ($0, farm.barnUp + 1) })); farm.barnUp += 1; gainXP(10 + farm.barnUp * 5, nil)
        case .expand(let id):
            guard let z = c.land.zones.first(where: { $0.id == id }), !farm.zones.contains(id) else { throw Refusal.invalid }; try need(z.level); guard touches(z) else { throw Refusal.invalid }
            try use(Dictionary(uniqueKeysWithValues: r.landMaterials.map { ($0, z.need) })); try pay(z.coins); farm.zones.append(id); bump("zone", 1); gainXP(z.level * 6, nil); out.append(.zone(id))
        case .clear(let n):
            guard c.land.obstacles.indices.contains(n), !farm.cleared.contains(n) else { throw Refusal.invalid }; let o = c.land.obstacles[n], k = c.land.obstacleKinds[o.kind]!; guard farm.zones.contains(o.zone) else { throw Refusal.invalid }
            try use([k.tool: 1]); farm.cleared.append(n); bump("curatat", 1); gainXP(k.xp, nil); out.append(.cleared(n))
        case .mine(let tool):
            try need(c.feature("mina")); guard let n = ["lopata": 2, "dinamita": 3, "butoi": 6][tool] else { throw Refusal.invalid }; try use([tool: 1]); bump("minerit", n)
            for _ in 0..<n { give(farm.dice.weighted([("min_argint", 5), ("min_aur", 3), ("min_platina", 2)])!, 1, nil, force: true) }; gainXP(n * 4, nil)
        case .fish(let q):
            try need(c.feature("pescuit")); guard farm.bait > 0 else { throw Refusal.missing(["momeala": 1]) }; farm.bait -= 1; if farm.bait == 4 { farm.baitAt = now }
            let n = q < 0.25 ? 0 : q < 0.7 ? 1 : q < 0.93 ? 2 : 3; if n > 0 { give("peste", n, nil, force: true); bump("pescuit", n); gainXP(n * 9, nil) }
        case .buyTool(let t): guard ["topor", "ferastrau", "tarnacop", "galeata", "lopata", "dinamita", "butoi"].contains(t) else { throw Refusal.invalid }; try room(t, 1); try pay(toolPrice(t)); give(t, 1, nil)
        case .repairStation: try need(c.feature("oras")); guard !farm.town.repaired, farm.town.repairEnd == nil else { throw Refusal.invalid }; try pay(12000); farm.town.repairEnd = now + 12 * 3600
        case .openService(let id): guard farm.town.repaired, let s = c.town.services.first(where: { $0.id == id }), !farm.town.services.contains(id) else { throw Refusal.invalid }; try need(s.level); try pay(s.coins); farm.town.services.append(id)
        case .welcome(let n):
            guard farm.town.guests.indices.contains(n), farm.town.guests[n].end == nil, let s = c.town.services.first(where: { $0.id == farm.town.guests[n].service }) else { throw Refusal.invalid }
            guard farm.town.guests.filter({ $0.service == s.id && $0.end != nil }).count < s.seats + farm.town.level / 4 else { throw Refusal.busy }; try use(farm.town.guests[n].needs); farm.town.guests[n].end = now + s.seconds
        case .farewell(let n):
            guard farm.town.guests.indices.contains(n), let e = farm.town.guests[n].end, e <= now else { throw Refusal.notReady }; let g = farm.town.guests.remove(at: n); let v = g.needs.reduce(0) { $0 + c.price($1.key) * $1.value }
            farm.town.reputation += 3; bump("oaspeti", 1); gainCoins(Int(Double(v) * 2.4), nil); gainXP(g.needs.reduce(0) { $0 + (c.items[$1.key]?.xp ?? 1) * $1.value } + 5, nil); if farm.dice.chance(0.35) { let m = material(); give(m, 1, nil, force: true); out.append(.drop(m)) }
        case .claim(let id):
            guard let k = c.achievements.first(where: { $0.id == id }), case let t = farm.claimed[id] ?? 0, t < k.goals.count, (farm.counters[k.counter] ?? 0) >= k.goals[t] else { throw Refusal.notReady }
            farm.claimed[id] = t + 1; let g = [2, 5, 12][min(t, 2)]; farm.gems += g; out.append(.gems(g)); gainXP([10, 80, 400][min(t, 2)], nil)
        case .claimTask(let n):
            guard farm.contest.tasks.indices.contains(n), !farm.contest.tasks[n].claimed, taskProgress(n) >= farm.contest.tasks[n].goal else { throw Refusal.notReady }; farm.contest.tasks[n].claimed = true; farm.contest.points += farm.contest.tasks[n].points; gainXP(20 + farm.level * 2, nil)
        case .claimContest:
            guard let p = farm.contest.last else { throw Refusal.notReady }; farm.contest.last = nil; let k = [12, 7, 4, 2][min(3, p - 1)]; farm.coupons += k; out.append(.coupons(k)); gainCoins(100 * (5 - min(4, p)) + farm.level * 10, nil)
        case .buyPet(let id): guard let p = c.pets[id], !farm.pets.contains(where: { $0.ref == id }) else { throw Refusal.invalid }; try need(p.level); if farm.coupons < p.coupons { throw Refusal.coupons(p.coupons - farm.coupons) }; farm.coupons -= p.coupons; farm.pets.append(Pet(ref: id, hungryAt: now))
        case .feedPet(let n): guard farm.pets.indices.contains(n) else { throw Refusal.invalid }; guard farm.pets[n].hungryAt <= now else { throw Refusal.notReady }; let p = c.pets[farm.pets[n].ref]!; try use([farm.count("morcov") >= 2 ? "morcov" : "grau": 2]); farm.pets[n].hungryAt = now + p.seconds; gainXP(p.xp, nil)
        case .settings(let s): farm.settings = s
        }
    }

    // MARK: prețuri și reguli folosite și de ecran

    public func duration(_ r: Recipe) -> Double { r.seconds * pace * (farm.stars(r.building) >= 3 ? 0.85 : 1) }
    public func slotCost(_ t: Thing) -> Int { 3 + max(0, t.slots - 2) * 3 }
    public var stallSlotCost: Int { 120 * (1 << min(8, farm.stall.count - 3)) }
    public func helperCost(_ i: String) -> Int { c.price(i) * (c.items[i]?.kind == "cultura" ? 5 : 2) * 2 }
    public func toolPrice(_ t: String) -> Int { c.price(t) * (t == "topor" ? 2 : 3) }
    public func sellTime(_ item: String, _ n: Int, _ price: Int) -> Double { let q = Double(price) / Double(max(1, c.topPrice(item, n))); let d = 0.7 + Double(abs(item.hashStable % 100)) / 160; return (60 + 5400 * pow(q, 3.2)) * d }
    public func count(_ kind: String, _ ref: String = "") -> Int { farm.things.filter { $0.kind == kind && (ref.isEmpty || $0.ref == ref) }.count }
    public func limit(_ kind: String, _ ref: String) -> Int {
        let l = min(50, farm.level) - 1
        switch kind { case "camp": return c.levels.plots[l]
        case "tarc": return (c.animals[ref]?.level ?? 99) > l + 1 ? 0 : min(c.levels.pens[l], ref == "gaina" ? 4 : 3)
        case "cladire": return (c.buildings[ref]?.level ?? 99) > l + 1 ? 0 : 1
        case "pom": return (c.trees[ref]?.level ?? 99) > l + 1 ? 0 : 2 + (l + 1 - c.trees[ref]!.level) / 4
        case "decor": return 40
        default: return 0 }
    }
    public func cost(_ kind: String, _ ref: String) -> Int {
        switch kind { case "camp": return 4 + max(0, count("camp") - 6) * 6
        case "tarc": return c.animals[ref]!.cost * 5 * (1 + 3 * count("tarc", ref)); case "cladire": return c.buildings[ref]!.cost
        case "pom": return c.trees[ref]!.cost; case "decor": return c.decor[ref]!.coins; default: return 0 }
    }
    private func build(_ kind: String, _ ref: String, _ x: Int?, _ y: Int?, _ now: Double) throws {
        guard ["camp", "tarc", "cladire", "pom", "decor"].contains(kind) else { throw Refusal.invalid }
        let l: Int; switch kind { case "camp": l = 1; case "tarc": l = c.animals[ref]?.level ?? 999; case "cladire": l = c.buildings[ref]?.level ?? 999; case "pom": l = c.trees[ref]?.level ?? 999; default: l = c.decor[ref]?.level ?? 999 }
        if l == 999 { throw Refusal.invalid }; try need(l); guard count(kind, ref) < limit(kind, ref) else { throw Refusal.limit }
        let s = c.size(kind: kind, ref: ref); let p: (Int, Int)
        if let x, let y { guard farm.free(x: x, y: y, w: s.0, h: s.1) else { throw Refusal.noRoom }; p = (x, y) } else { guard let q = farm.spot(w: s.0, h: s.1, near: kind == "camp" ? (21, 22) : (19, 19)) else { throw Refusal.noRoom }; p = q }
        if kind == "decor", let k = c.decor[ref]?.coupons, k > 0 { if farm.coupons < k { throw Refusal.coupons(k - farm.coupons) }; farm.coupons -= k }
        try pay(cost(kind, ref)); var t = Thing(id: farm.nextID, kind: kind, ref: ref, x: p.0, y: p.1); farm.nextID += 1
        switch kind { case "tarc": t.animals = [Animal()]; case "cladire": t.slots = c.buildings[ref]!.slots; t.start = now; t.end = now + c.buildings[ref]!.buildSeconds; gainXP(5 + l * 4, nil)
        case "pom": t.left = c.trees[ref]!.harvests; t.start = now; t.end = now + c.trees[ref]!.seconds; default: break }
        farm.things.append(t); out.append(.built(t.id))
    }
    public func touches(_ z: ZoneInfo) -> Bool { c.land.zones.contains { o in farm.zones.contains(o.id) && ((o.x == z.x && abs(o.y - z.y) == 5) || (o.y == z.y && abs(o.x - z.x) == 5)) } }
}

extension String { /// Sumă stabilă între porniri (hashValue nu este).
    var hashStable: Int { var h: UInt32 = 2166136261; for b in utf8 { h = (h ^ UInt32(b)) &* 16777619 }; return Int(h & 0xffffff) } }
