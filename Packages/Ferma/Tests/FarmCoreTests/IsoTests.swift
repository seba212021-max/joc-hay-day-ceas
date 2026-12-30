import XCTest
@testable import FarmCore
final class IsoTests: XCTestCase {
    func testCellAndPointAreInverse() {
        for x in stride(from: -3.0, through: 40, by: 1.7) { for y in stride(from: -2.0, through: 40, by: 2.3) { let p = Iso.point(x, y), c = Iso.cell(p.x, p.y); XCTAssertEqual(c.x, x, accuracy: 1e-9); XCTAssertEqual(c.y, y, accuracy: 1e-9) } }
        let p = Iso.point(7.5, 9.5); XCTAssertTrue(Iso.tile(p.x, p.y) == (7, 9))
    }
    func testFastDragSkipsNoField() {
        let a = Iso.point(4.5, 10.5), b = Iso.point(4.5, 19.5), cells = Iso.path(from: a, to: b)
        for y in 10...19 { XCTAssertTrue(cells.contains { $0 == (4, y) }, "lipsește \(y)") }
        XCTAssertEqual(cells.count, 10); XCTAssertEqual(Iso.path(from: a, to: a).count, 1)
    }
    func testNearThingsCoverFarThings() {
        XCTAssertLessThan(Iso.depth(x: 5, y: 5, w: 1, h: 1), Iso.depth(x: 6, y: 5, w: 1, h: 1)); XCTAssertLessThan(Iso.depth(x: 5, y: 5, w: 3, h: 3), Iso.depth(x: 8, y: 6, w: 1, h: 1))
    }
    private func lens() -> Lens { Lens(x: 0, y: 1400, view: (416, 496), world: (-1024, 0, 1024, 3072)) }
    func testCameraStaysOnTheMap() {
        var l = lens(); l.drag(dx: 99999, dy: 99999); XCTAssertEqual(l.map(0, 0).x, -1024, accuracy: 1e-6); XCTAssertEqual(l.map(0, 0).y, 0, accuracy: 1e-6)
        l.drag(dx: -99999, dy: -99999); XCTAssertEqual(l.map(416, 496).x, 1024, accuracy: 1e-6); XCTAssertEqual(l.map(416, 496).y, 3072, accuracy: 1e-6)
        _ = l.turn(-1); for _ in 0..<120 { l.advance(1 / 60); XCTAssertLessThanOrEqual(l.map(416, 496).x, 1024 + 1e-6) }; XCTAssertEqual(l.zoom, Lens.steps[0]); XCTAssertFalse(l.moving)
    }
    func testZoomHasThreeStepsAndFlingStops() {
        var l = lens(); XCTAssertTrue(l.turn(1)); XCTAssertFalse(l.turn(1)); XCTAssertTrue(l.turn(-1)); XCTAssertTrue(l.turn(-1)); XCTAssertFalse(l.turn(-1))
        l.fling(vx: 900, vy: -400); let x = l.x; for _ in 0..<240 { l.advance(1 / 60) }; XCTAssertLessThan(l.x, x); XCTAssertFalse(l.moving)
    }
    func testEdgeScrollsOnlyNearTheEdge() {
        var l = lens(); XCTAssertFalse(l.edge(208, 248, dt: 0.016)); let y = l.y; XCTAssertTrue(l.edge(208, 490, dt: 0.016)); XCTAssertGreaterThan(l.y, y)
    }
}
