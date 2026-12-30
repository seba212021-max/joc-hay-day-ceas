import XCTest
@testable import FarmCore

let t0 = 1_800_000_000.0
extension Engine {
    static func fresh(_ seed: UInt64 = 5, level: Int = 1, coins: Int = 0) -> Engine {
        var f = Engine.newFarm(now: t0, seed: seed); f.tutorial = Engine.tutorialEnd; f.xp = Content.shared.levels.xp[level - 1]; f.coins += coins; return Engine(f)
    }
    func ok(_ a: Action, _ now: Double, file: StaticString = #filePath, line: UInt = #line) { if case .failure(let r) = apply(a, now: now) { XCTFail("\(a): \(r.text)", file: file, line: line) } }
    func no(_ a: Action, _ now: Double, _ want: Refusal? = nil, file: StaticString = #filePath, line: UInt = #line) {
        let was = farm.items, coins = farm.coins
        switch apply(a, now: now) { case .success: XCTFail("\(a) trebuia refuzată", file: file, line: line)
        case .failure(let r): if let want { XCTAssertEqual(r, want, file: file, line: line) }; XCTAssertEqual(farm.items, was, file: file, line: line); XCTAssertEqual(farm.coins, coins, file: file, line: line) }
    }
    var fields: [Thing] { farm.things.filter { $0.kind == "camp" } }
    func first(_ k: String, _ r: String = "") -> Thing { farm.things.first { $0.kind == k && (r.isEmpty || $0.ref == r) }! }
}

final class RuleTests: XCTestCase {
    func testPlantAndHarvestDoublesTheSeed() {
        let e = Engine.fresh(), f = e.fields[0]; e.ok(.harvest(f.id), t0); XCTAssertEqual(e.farm.count("grau"), 6)
        e.ok(.plant(f.id, "grau"), t0); XCTAssertEqual(e.farm.count("grau"), 5); e.no(.harvest(f.id), t0 + 119, .notReady); e.no(.plant(f.id, "grau"), t0, .busy)
        e.ok(.harvest(f.id), t0 + 120); XCTAssertEqual(e.farm.count("grau"), 7); e.no(.plant(f.id, "capsuna"), t0 + 121, .level(31))
    }
    func testCropsNeverWither() { let e = Engine.fresh(); e.advance(t0 + 400 * 86400); e.ok(.harvest(e.fields[0].id), t0 + 400 * 86400) }
    func testFullSiloRefusesHarvestAndQuickSellFreesIt() {
        let e = Engine.fresh(); e.farm.items["grau"] = 46; e.no(.harvest(e.fields[0].id), t0, .siloFull); e.ok(.quickSell("grau", 10), t0); e.ok(.harvest(e.fields[0].id), t0)
    }
    func testSeedCanAlwaysBeObtained() { let e = Engine.fresh(); e.farm.items = [:]; e.farm.coins = 0; e.ok(.buySeed("grau"), t0); XCTAssertEqual(e.farm.count("grau"), 1); e.no(.buySeed("grau"), t0) }
    func testAnimalsNeedFood() {
        let e = Engine.fresh(), p = e.first("tarc"); e.ok(.feed(p.id, 0), t0); e.no(.feed(p.id, 0), t0, .busy); e.no(.collect(p.id, 0), t0 + 100, .notReady)
        e.ok(.collect(p.id, 0), t0 + 1200); XCTAssertEqual(e.farm.count("ou"), 1); e.farm.items["hrana_gaini"] = nil; e.no(.feed(p.id, 0), t0 + 1300, .missing(["hrana_gaini": 1]))
    }
    func testQueueRunsOneAfterAnotherWhileClosed() {
        let e = Engine.fresh(), b = e.first("cladire", "cuptor"); e.farm.items["grau"] = 20
        for _ in 0..<3 { e.ok(.enqueue(b.id, "paine"), t0) }; e.no(.enqueue(b.id, "paine"), t0, .queueFull); XCTAssertEqual(e.farm.count("grau"), 11)
        e.advance(t0 + 650); XCTAssertEqual(e.first("cladire", "cuptor").ready.count, 2); XCTAssertEqual(e.first("cladire", "cuptor").queue.count, 1)
        e.advance(t0 + 901); XCTAssertEqual(e.first("cladire", "cuptor").ready.count, 3); e.ok(.take(b.id), t0 + 902); XCTAssertEqual(e.farm.count("paine"), 1)
    }
    func testClockSetBackKeepsRemainingTime() {
        let e = Engine.fresh(), f = e.fields[0]; e.ok(.harvest(f.id), t0); e.ok(.plant(f.id, "grau"), t0); e.advance(t0 + 50)
        e.advance(t0 - 86400); XCTAssertEqual(e.farm.thing(f.id)!.end - (t0 - 86400), 70, accuracy: 0.01); e.no(.harvest(f.id), t0 - 86400 + 69, .notReady); e.ok(.harvest(f.id), t0 - 86400 + 71)
    }
    func testStorageUpgradeCostsGrow() {
        let e = Engine.fresh(); for m in Content.shared.rules.siloMaterials { e.farm.items[m] = 3 }
        e.ok(.upgradeSilo, t0); XCTAssertEqual(e.farm.siloCap, 75); e.ok(.upgradeSilo, t0); XCTAssertEqual(e.farm.siloCap, 100); e.no(.upgradeSilo, t0)
    }
    func testTruckBringsTheRewardOnce() {
        let e = Engine.fresh(level: 6); e.advance(t0); XCTAssertEqual(e.farm.orders.count, 3); let o = e.farm.orders[0]; e.no(.deliver(o.id), t0); for (k, v) in o.needs { e.farm.items[k] = v }
        let coins = e.farm.coins; e.ok(.deliver(o.id), t0); XCTAssertEqual(e.farm.coins, coins); e.advance(t0 + 13); XCTAssertEqual(e.farm.coins, coins + o.coins); e.advance(t0 + 60); XCTAssertEqual(e.farm.coins, coins + o.coins); XCTAssertEqual(e.farm.orders.count, 3)
    }
    func testDiscardedOrderReturnsLater() { let e = Engine.fresh(level: 6); e.advance(t0); let id = e.farm.orders[1].id; e.ok(.discard(id), t0); XCTAssertGreaterThan(e.farm.orders[1].readyAt, t0); e.advance(t0 + 2000); XCTAssertNotEqual(e.farm.orders[1].id, id) }
    func testOrdersAreNeverAllImpossible() {
        for s in 1...40 { let e = Engine.fresh(UInt64(s), level: 1 + s); e.advance(t0); guard e.farm.unlocked("camion") else { continue }; let can = e.makeable()
            for o in e.farm.orders { XCTAssertTrue(o.needs.keys.allSatisfy { can.contains($0) }); XCTAssertFalse(o.needs.isEmpty) }
            XCTAssertTrue(e.farm.orders.contains { $0.needs.keys.allSatisfy { Content.shared.crops[$0] != nil } || e.farm.has($0.needs) }) }
    }
    func testStallSellsFasterWhenCheapOrAdvertised() {
        let e = Engine.fresh(level: 7); e.farm.items["grau"] = 30; XCTAssertLessThan(e.sellTime("grau", 10, 10), e.sellTime("grau", 10, 36)); e.no(.post(0, "grau", 10, 37), t0, .invalid)
        e.ok(.post(0, "grau", 10, 36), t0); let at = e.farm.stall[0]!.sellAt; e.ok(.advertise(0), t0); XCTAssertLessThan(e.farm.stall[0]!.sellAt, at); e.no(.advertise(0), t0)
        e.no(.cash(0), t0, .notReady); let c = e.farm.coins; e.advance(at); e.ok(.cash(0), at); XCTAssertGreaterThanOrEqual(e.farm.coins, c + 36); XCTAssertNil(e.farm.stall[0])
    }
    func testBoatPaysPerCrateAndForFullLoad() {
        let e = Engine.fresh(level: 18, coins: 5000); e.ok(.repairBoat, t0); e.advance(t0 + 6 * 3600 + 1); XCTAssertEqual(e.farm.boat.crates.count, 9); let c = e.farm.coupons
        for i in 0..<9 { let k = e.farm.boat.crates[i]; e.farm.items[k.item] = k.count; e.ok(.fillCrate(i), t0 + 6 * 3600 + 2) }; XCTAssertEqual(e.farm.coupons, c + 3); XCTAssertTrue(e.farm.boat.crates.isEmpty)
        e.advance(t0 + 10 * 3600); XCTAssertEqual(e.farm.boat.crates.count, 9); e.advance(t0 + 27 * 3600); XCTAssertTrue(e.farm.boat.crates.isEmpty)
    }
    func testExpansionNeedsNeighboursAndClearing() {
        let e = Engine.fresh(level: 20, coins: 50000); for m in Content.shared.rules.landMaterials { e.farm.items[m] = 20 }; e.no(.expand("3_1"), t0); e.ok(.expand("3_2"), t0)
        let k = Content.shared.land.obstacles.firstIndex { $0.zone == "3_2" }!, o = Content.shared.land.obstacles[k]; XCTAssertFalse(e.farm.free(x: o.x, y: o.y, w: 1, h: 1))
        e.farm.items["topor"] = 5; e.farm.items["tarnacop"] = 5; e.farm.items["galeata"] = 5; e.ok(.clear(k), t0); XCTAssertTrue(e.farm.free(x: o.x, y: o.y, w: 1, h: 1))
    }
    func testBuildAndMoveRespectTheGround() {
        let e = Engine.fresh(level: 9, coins: 9000); e.ok(.build("cladire", "moara", nil, nil), t0); e.no(.build("cladire", "moara", nil, nil), t0, .limit); let m = e.first("cladire", "moara"); e.no(.enqueue(m.id, "hrana_gaini"), t0, .busy); e.ok(.speedBuild(m.id), t0); e.ok(.enqueue(m.id, "hrana_gaini"), t0)
        e.no(.move(m.id, 15, 15), t0, .noRoom); let s = e.farm.spot(w: 2, h: 2, near: (24, 24))!; e.ok(.move(m.id, s.0, s.1), t0)
    }
    func testMasteryShortensWork() { let e = Engine.fresh(); let r = Content.shared.recipes["paine"]!; XCTAssertEqual(e.duration(r), 300); e.farm.mastery["cuptor"] = 500; XCTAssertEqual(e.duration(r), 255) }
    func testFinishedGoodsWaitOnlyUpToALimit() {
        let e = Engine.fresh(); let b = e.first("cladire", "cuptor"); let i = e.farm.things.firstIndex { $0.id == b.id }!; e.farm.items["grau"] = 20
        e.farm.things[i].ready = Array(repeating: "paine", count: Engine.readyLimit); e.no(.enqueue(b.id, "paine"), t0, .collectFirst); XCTAssertEqual(e.farm.items["grau"], 20)
        e.ok(.take(b.id), t0); e.ok(.enqueue(b.id, "paine"), t0)
    }
    func testTutorialCanBeFinished() {
        let e = Engine(Engine.newFarm(now: t0, seed: 3)); var now = t0; for f in e.fields { e.ok(.harvest(f.id), now) }; XCTAssertEqual(e.farm.tutorial, 1)
        for f in e.fields where e.farm.tutorial == 1 { e.ok(.plant(f.id, "grau"), now) }; XCTAssertEqual(e.farm.tutorial, 2); let b = e.first("cladire", "cuptor")
        e.ok(.enqueue(b.id, "paine"), now); XCTAssertEqual(e.farm.tutorial, 3); let p = e.first("tarc"); for i in p.animals.indices { e.ok(.feed(p.id, i), now) }; XCTAssertEqual(e.farm.tutorial, 4)
        now += 121; e.ok(.collect(p.id, 0), now); XCTAssertEqual(e.farm.tutorial, Engine.tutorialEnd)
    }
    func testNoticesAreGroupedAndQuietAtNight() {
        let e = Engine.fresh(); for f in e.fields { e.ok(.harvest(f.id), t0); e.ok(.plant(f.id, "grau"), t0) }; e.ok(.feed(e.first("tarc").id, 0), t0)
        let day = e.farm.notices(after: t0) { _ in 12 }; XCTAssertEqual(day.count, 2); XCTAssertGreaterThanOrEqual(day[1].at - day[0].at, 1800); XCTAssertEqual(day[0].text, "6 lucruri sunt gata")
        let night = e.farm.notices(after: t0) { $0 < t0 + 8 * 3600 ? 23 : 9 }; XCTAssertEqual(night.count, 1); XCTAssertGreaterThanOrEqual(night[0].at, t0 + 8 * 3600)
    }
}

final class ContentTests: XCTestCase {
    let c = Content.shared
    func testEverythingRefersToSomethingReal() {
        for r in c.recipeList { XCTAssertNotNil(c.items[r.item]); XCTAssertNotNil(c.buildings[r.building]); XCTAssertGreaterThan(r.seconds, 0); for (k, v) in r.needs { XCTAssertNotNil(c.items[k], k); XCTAssertGreaterThan(v, 0); XCTAssertLessThanOrEqual(c.items[k]!.level, r.level, "\(r.item) cere \(k), deblocat mai târziu") }; XCTAssertLessThanOrEqual(c.buildings[r.building]!.level, max(3, r.level), r.item) }
        for a in c.animalList { XCTAssertNotNil(c.items[a.product]); XCTAssertNotNil(c.recipes[a.feed]) }; for t in c.treeList { XCTAssertEqual(c.items[t.item]?.kind, "fruct") }
        for s in c.town.services { for g in s.goods { XCTAssertNotNil(c.recipes[g], g) } }
    }
    func testVarietyAndUsefulness() {
        XCTAssertGreaterThanOrEqual(c.itemList.filter { $0.kind == "produs" }.count, 45)
        for i in c.itemList where ["cultura", "animal", "fruct"].contains(i.kind) { XCTAssertGreaterThanOrEqual(c.recipeList.filter { $0.needs[i.id] != nil }.count, 3, i.name) }
    }
    func testLevels() { XCTAssertEqual(c.levels.xp.count, 50); XCTAssertEqual(c.levels.plots.count, 50); for (a, b) in zip(c.levels.xp, c.levels.xp.dropFirst()) { XCTAssertLessThan(a, b) }; for n in 1...50 { XCTAssertFalse(c.unlocks(at: n).isEmpty && !c.rules.features.values.contains(n) && !c.land.zones.contains { $0.level == n } && !c.town.services.contains { $0.level == n } && (n == 1 || (c.levels.plots[n - 1] == c.levels.plots[n - 2] && c.levels.pens[n - 1] == c.levels.pens[n - 2])), "nivelul \(n)") } }
    func testStartFitsTheLand() { let e = Engine.fresh(); for t in e.farm.things { XCTAssertTrue(e.farm.free(x: t.x, y: t.y, w: t.size.0, h: t.size.1, ignoring: t.id), t.kind) } }
    func testProductsAreWorthMoreThanTheirParts() { for r in c.recipeList where c.items[r.item]!.kind == "produs" { XCTAssertGreaterThan(c.price(r.item), r.needs.reduce(0) { $0 + c.price($1.key) * $1.value }, r.item) } }
}
