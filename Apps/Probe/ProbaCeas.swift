import XCTest

/// Teste pe simulatorul de 46 mm: tutorialul cap-coadă, recolta trasă cu degetul, fiecare meniu deschis și închis.
@MainActor final class ProbaCeas: XCTestCase {
    private let a = XCUIApplication()
    override func setUp() async throws { continueAfterFailure = false }
    private func start(_ scene: String) { a.launchArguments = ["-scena", scene]; a.launch(); XCTAssertTrue(a.wait(for: .runningForeground, timeout: 90)); XCTAssertTrue(map.waitForExistence(timeout: 60)); sleep(3) }
    private var map: XCUIElement { a.descendants(matching: .any).matching(identifier: "harta").firstMatch }
    /// Punct față de mijlocul ecranului, în puncte.
    private func at(_ x: Double, _ y: Double) -> XCUICoordinate { let f = a.frame; return a.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: f.midX + x, dy: f.midY + y)) }
    private func button(_ n: String) -> XCUIElement { a.buttons[n].firstMatch }
    private func press(_ n: String, _ file: StaticString = #filePath, _ line: UInt = #line) { let b = button(n); XCTAssertTrue(b.waitForExistence(timeout: 12), "Lipsește butonul „\(n)”", file: file, line: line); b.tap() }
    private func seen(_ n: String, _ t: Double = 12) -> Bool { a.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", n)).firstMatch.waitForExistence(timeout: t) }
    private var harvested: Int { Int(map.value as? String ?? "") ?? 0 }

    /// La fiecare pas camera aduce lucrul arătat în mijloc, iar un câmp vecin este la (±20, 13) puncte.
    func testTutorialul() {
        start("start")
        func sweep() { at(0, 9).press(forDuration: 0.1, thenDragTo: at(40, 34)); at(-20, 22).press(forDuration: 0.1, thenDragTo: at(20, 47)) }
        at(0, 9).tap(); press("Seceră"); sweep(); XCTAssertTrue(seen("pământul gol"), "Recolta nu s-a încheiat"); sleep(2)
        at(0, 9).tap(); press("Grâu"); sweep(); XCTAssertTrue(seen("cuptorul"), "Semănatul nu s-a încheiat"); sleep(2)
        at(0, 0).tap(); press("Produ Pâine de casă"); press("Închide"); XCTAssertTrue(seen("găinile"), "Pâinea nu s-a pus la copt"); sleep(2)
        at(0, 9).tap(); let feed = a.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Grăun'")).firstMatch; XCTAssertTrue(feed.waitForExistence(timeout: 10)); feed.tap(); at(-6, 4).press(forDuration: 0.1, thenDragTo: at(10, 14))
        XCTAssertTrue(seen("Atinge găinile", 200), "Ouăle nu au apărut"); sleep(2)
        at(0, 9).tap(); press("Coș"); at(-6, 4).press(forDuration: 0.1, thenDragTo: at(10, 14)); XCTAssertTrue(button("Meniu").waitForExistence(timeout: 15), "Tutorialul nu s-a încheiat")
    }
    func testTragePesteNouaCampuri() {
        start("culturi"); XCUIDevice.shared.rotateDigitalCrown(delta: -1.2, velocity: 1); sleep(2); let was = harvested
        at(0, 9).tap(); press("Seceră"); at(-60, 9).press(forDuration: 0.1, thenDragTo: at(62, 12)); sleep(1); at(-60, 24).press(forDuration: 0.1, thenDragTo: at(62, 27)); sleep(1)
        XCTAssertGreaterThanOrEqual(harvested - was, 9, "Prea puține câmpuri recoltate dintr-o trecere")
    }
    func testFiecareMeniu() {
        start("plina")
        for n in ["Magazin", "Hambar", "Siloz", "Comenzi", "Tarabă", "Ziar", "Vizitatori", "Roată", "Realizări", "Prieteni", "Ajutor", "Barcă", "Întrecere", "Mină", "Pescuit", "Sat", "Setări"] {
            press("Meniu"); let b = button(n); var k = 0; while !(b.exists && b.isHittable) && k < 6 { a.swipeUp(velocity: .slow); k += 1 }; XCTAssertTrue(b.exists, "Lipsește meniul „\(n)”"); b.tap()
            let x = button("Închide"); XCTAssertTrue(x.waitForExistence(timeout: 10), "„\(n)” nu se poate închide"); let s = XCTAttachment(screenshot: a.screenshot()); s.name = n; s.lifetime = .keepAlways; add(s); x.tap(); XCTAssertTrue(button("Meniu").waitForExistence(timeout: 10), "„\(n)” nu s-a închis")
        }
    }
}
