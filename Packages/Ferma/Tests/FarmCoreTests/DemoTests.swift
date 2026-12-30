import XCTest
@testable import FarmCore

final class DemoTests: XCTestCase {
    /// Fermele demonstrative respectă aceleași reguli de așezare ca o fermă jucată.
    func testDemoFarmsAreLegal() {
        for n in Demo.names {
            let f = Demo.farm(n, now: 1_800_000_000); XCTAssertFalse(f.things.isEmpty)
            for t in f.things { let s = t.size; XCTAssertTrue(f.free(x: t.x, y: t.y, w: s.0, h: s.1, ignoring: t.id), "\(n): \(t.kind) \(t.ref) la \(t.x),\(t.y)") }
            let e = Engine(f); e.advance(1_800_000_100); XCTAssertGreaterThanOrEqual(e.farm.things.count, f.things.count)
        }
        let p = Demo.farm("plina", now: 1_800_000_000); XCTAssertEqual(p.level, 50); XCTAssertEqual(p.things.filter { $0.kind == "cladire" }.count, Content.shared.buildingList.count); XCTAssertEqual(p.things.filter { $0.kind == "camp" }.count, Content.shared.levels.plots[49])   // exact cât permite jocul la nivelul 50
    }
}
