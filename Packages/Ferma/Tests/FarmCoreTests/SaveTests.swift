import XCTest
@testable import FarmCore

final class SaveTests: XCTestCase {
    var dir: URL!
    override func setUp() { dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString) }
    override func tearDown() { try? FileManager.default.removeItem(at: dir) }
    func testRoundTrip() throws { let e = Engine.fresh(level: 30, coins: 999); e.advance(t0 + 10); XCTAssertEqual(try SaveStore.decode(SaveStore.encode(e.farm)), e.farm) }
    func testCorruptFileFallsBackToTheCopy() throws {
        let s = SaveStore(folder: dir), e = Engine.fresh(); s.save(e.farm, wait: true); e.farm.coins = 777; s.save(e.farm, wait: true); XCTAssertEqual(s.load()?.farm.coins, 777); XCTAssertEqual(s.load()?.recovered, false)
        for bad in [Data(), Data("FERMA 1 0\n{}".utf8), try SaveStore.encode(e.farm).dropLast(9)] { try bad.write(to: s.main); let l = s.load(); XCTAssertEqual(l?.recovered, true); XCTAssertEqual(l?.farm.coins, 60) }
        // o salvare nouă după recuperare nu are voie să strice copia bună
        s.save(e.farm, wait: true); XCTAssertEqual(s.load()?.farm.coins, 777); XCTAssertNoThrow(try SaveStore.decode(Data(contentsOf: s.copy(1))))
    }
    func testKeepsThreeCopies() throws { let s = SaveStore(folder: dir), e = Engine.fresh(); for i in 0..<5 { e.farm.coins = i; s.save(e.farm, wait: true); for n in 1...2 { try? FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSinceNow: -90000)], ofItemAtPath: s.copy(n).path) } }; for n in 1...3 { XCTAssertNoThrow(try SaveStore.decode(Data(contentsOf: s.copy(n)))) } }
    func testOldAndNewerSchemas() throws {
        let old = Data(#"{"monede":123,"xp":49,"items":{"grau":9},"things":[]}"#.utf8); let d = Data("FERMA 0 \(SaveStore.sum(old))\n".utf8) + old; let f = try SaveStore.decode(d); XCTAssertEqual(f.coins, 123); XCTAssertEqual(f.count("grau"), 9); XCTAssertEqual(f.schema, FarmInfo.schema); XCTAssertEqual(f.stall.count, 3)
        XCTAssertThrowsError(try SaveStore.decode(Data("FERMA 99 \(SaveStore.sum(old))\n".utf8) + old))
    }
    /// Salvarea fiecărei versiuni publicate stă în Fixtures; versiunea curentă trebuie să o poată încărca.
    func testPublishedSavesStillLoad() throws {
        let u = Bundle.module.resourceURL!.appendingPathComponent("Fixtures"); let all = try FileManager.default.contentsOfDirectory(at: u, includingPropertiesForKeys: nil).filter { $0.pathExtension == "fermasave" }; XCTAssertFalse(all.isEmpty)
        for f in all { let farm = try SaveStore.decode(Data(contentsOf: f)); XCTAssertGreaterThan(farm.level, 1); XCTAssertFalse(farm.things.isEmpty); let e = Engine(farm); var b = Bot(); XCTAssertGreaterThan(b.visit(e, now: farm.clock + 86400, day: 1), 0) }
    }
}
