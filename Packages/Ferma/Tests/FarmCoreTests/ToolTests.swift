import XCTest
@testable import FarmCore
final class ToolTests: XCTestCase {
    private func field(_ f: Farm, _ n: Int = 0) -> Thing { f.things.filter { $0.kind == "camp" }[n] }
    func testOneSwipeHarvestsThenPlantsWholeField() {
        let e = Engine(Engine.newFarm(now: 0, seed: 1)); XCTAssertEqual(e.farm.tray(for: .thing(field(e.farm).id), now: 1), [.sickle])
        func swipe(_ t: Tool) { for y in [21.5, 22.5] { for (x, y) in Iso.path(from: Iso.point(18.5, y), to: Iso.point(22.5, y)) { for a in e.farm.use(t, at: Double(x) + 0.5, Double(y) + 0.5, now: 1) { _ = e.apply(a, now: 1) } } } }
        swipe(.sickle); XCTAssertTrue(e.farm.things.filter { $0.kind == "camp" }.allSatisfy { $0.crop == nil }); XCTAssertGreaterThanOrEqual(e.farm.count("grau"), 12)
        XCTAssertEqual(e.farm.tray(for: .thing(field(e.farm).id), now: 1).first, .seed("grau"))
        swipe(.seed("grau")); XCTAssertTrue(e.farm.things.filter { $0.kind == "camp" }.allSatisfy { $0.crop == "grau" }); XCTAssertTrue(e.farm.tray(for: .thing(field(e.farm).id), now: 1).isEmpty)
    }
    func testBasketAndFeedWorkOnThePen() {
        let e = Engine(Engine.newFarm(now: 0, seed: 1)); let pen = e.farm.things.first { $0.kind == "tarc" }!; e.farm.items["hrana_gaina"] = nil; let feed = Content.shared.animals["gaina"]!.feed; e.farm.items[feed] = 9
        XCTAssertEqual(e.farm.tray(for: .thing(pen.id), now: 1), [.feed]); let a = e.farm.use(.feed, at: Double(pen.x) + 1, Double(pen.y) + 1, now: 1); XCTAssertEqual(a.count, 3); a.forEach { _ = e.apply($0, now: 1) }
        XCTAssertTrue(e.farm.tray(for: .thing(pen.id), now: 2).isEmpty); XCTAssertEqual(e.farm.use(.basket, at: Double(pen.x) + 1, Double(pen.y) + 1, now: 99999).count, 3)
    }
    func testTouchForgivesNearMissesAndKnowsLockedLand() {
        var f = Engine.newFarm(now: 0, seed: 1); let h = f.things.first { $0.kind == "casa" }!, c = Content.shared.land
        XCTAssertEqual(f.touch(Double(h.x) + 1, Double(h.y) - 0.3), .thing(h.id))
        let z = c.zones.first { $0.level > 1 && ($0.x + $0.w < 14 || $0.y + $0.h < 14) }!; XCTAssertEqual(f.touch(Double(z.x) + 2, Double(z.y) + 2), .locked(z.id))
        let o = c.obstacles[0]; f.zones.append(o.zone); XCTAssertEqual(f.touch(Double(o.x) + 0.5, Double(o.y) + 0.5), .obstacle(0)); XCTAssertEqual(f.tray(for: .obstacle(0), now: 0).count, 1)
        let tool = c.obstacleKinds[o.kind]!.tool; XCTAssertEqual(f.use(.clear(tool), at: Double(o.x) + 0.5, Double(o.y) + 0.5, now: 0), [.clear(0)]); XCTAssertTrue(f.use(.sickle, at: Double(o.x) + 0.5, Double(o.y) + 0.5, now: 0).isEmpty)
    }
}
