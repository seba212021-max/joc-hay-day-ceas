import XCTest
@testable import FarmCore

/// 10.000 de secvențe aleatorii: nimic negativ, nimic pierdut sau dublat, capacitatea respectată, niciodată blocaj.
final class ChaosTests: XCTestCase {
    func total(_ f: Farm, _ i: String) -> Int { f.count(i) + f.stall.compactMap { $0 }.filter { $0.item == i && !$0.sold }.reduce(0) { $0 + $1.count } }
    func action(_ e: Engine, _ d: inout Dice) -> Action {
        let f = e.farm, c = Content.shared; let t = d.pick(f.things)!, item = d.pick(c.itemList)!.id, crop = d.pick(c.cropList)!.item, n = d.int(-1...12)
        switch d.int(0...37) {
        case 0...4: return .plant(d.pick(e.fields)!.id, d.chance(0.7) ? "grau" : crop); case 5...8: return .harvest(d.pick(e.fields)!.id); case 9, 10: return .feed(t.id, n); case 11, 12: return .collect(t.id, n)
        case 13, 14: return .enqueue(t.id, d.pick(c.recipeList.filter { t.ref.isEmpty || $0.building == t.ref })?.item ?? "paine"); case 15, 16: return .take(t.id)
        case 17: return .build(d.pick(["camp", "tarc", "cladire", "pom", "decor", "casa"])!, d.pick(c.buildingList.map(\.id) + c.animalList.map(\.id) + c.treeList.map(\.id) + c.decorList.map(\.id) + [""])!, nil, nil)
        case 18: return .move(t.id, d.int(-3...40), d.int(-3...40)); case 19: return .deliver(d.pick(f.orders)?.id ?? 0); case 20: return .discard(d.pick(f.orders)?.id ?? 0)
        case 21: return .post(n, item, d.int(-2...12), d.int(-5...400)); case 22: return .cash(n); case 23: return .withdraw(n); case 24: return .buyOffer(n); case 25: return .serve(n); case 26: return .fillCrate(n)
        case 27: return .spin(d.int(0...50)); case 28: return .openChest(n); case 29: return .hire(item); case 30: return d.chance(0.5) ? .upgradeSilo : .upgradeBarn; case 31: return .expand(d.pick(c.land.zones)!.id)
        case 32: return .clear(d.int(-1...120)); case 33: return d.chance(0.5) ? .fish(d.unit()) : .mine("lopata"); case 34: return .speedField(t.id); case 35: return .quickSell(item, n); case 36: return .buyAnimal(t.id); default: return .buySeed(crop) }
    }
    func run(_ range: Range<Int>) {
        for s in range {
            var d = Dice(UInt64(s) &* 7919 &+ 13); let e = Engine.fresh(UInt64(s), level: d.int(1...50), coins: d.int(0...60000)); var now = t0
            for _ in 0..<30 {
                now += d.chance(0.06) ? -Double(d.int(0...90000)) : Double(d.int(0...2500)); e.advance(now); let before = e.farm, a = action(e, &d), r = e.apply(a, now: now), f = e.farm
                XCTAssertTrue(f.items.values.allSatisfy { $0 > 0 } && f.coins >= 0 && f.gems >= 0 && f.coupons >= 0, "\(s): \(a)")
                switch r {
                case .failure: XCTAssertEqual(before.items, f.items, "\(s): refuzul \(a) a schimbat depozitul"); XCTAssertEqual(before.things, f.things)
                case .success(let ev):
                    // capacitatea: recoltarea obișnuită nu trece peste limită (doar răsplățile au voie)
                    let bonus = ev.contains { if case .drop = $0 { return true }; if case .level = $0 { return true }; if case .chest = $0 { return true }; return false }
                    switch a { case .harvest, .collect, .take, .buyOffer, .withdraw: if !bonus { XCTAssertTrue(f.siloUsed <= max(f.siloCap, before.siloUsed) && f.barnUsed <= max(f.barnCap, before.barnUsed), "\(s): \(a)") }; default: break }
                    if case .post(_, let i, _, _) = a { XCTAssertEqual(total(before, i), total(f, i), "\(s): \(a)") }
                    if case .move = a { XCTAssertEqual(before.items, f.items) }
                }
                XCTAssertEqual(Set(f.things.map(\.id)).count, f.things.count)
            }
            // fără suprapuneri și fără blocaj: mereu se poate planta, recolta sau vinde ceva
            for t in e.farm.things { XCTAssertTrue(e.farm.free(x: t.x, y: t.y, w: t.size.0, h: t.size.1, ignoring: t.id), "\(s): \(t.kind) \(t.ref)") }
            let far = now + 90000; e.advance(far)
            if let f = e.fields.first(where: { $0.crop != nil }) { if case .failure = e.apply(.harvest(f.id), now: far) { guard let i = e.farm.items.first(where: { Content.shared.items[$0.key]!.inSilo }) else { XCTFail("\(s): blocaj"); continue }; e.ok(.quickSell(i.key, i.value), far); e.ok(.harvest(f.id), far) } }
            else { if e.farm.count("grau") == 0 { if case .failure = e.apply(.buySeed("grau"), now: far) { let i = e.farm.items.first { Content.shared.items[$0.key]!.inSilo }!; e.ok(.quickSell(i.key, i.value), far); e.ok(.buySeed("grau"), far) } }; e.ok(.plant(e.fields[0].id, "grau"), far) }
        }
    }
    func testA() { run(0..<2500) }
    func testB() { run(2500..<5000) }
    func testC() { run(5000..<7500) }
    func testD() { run(7500..<10000) }
}
