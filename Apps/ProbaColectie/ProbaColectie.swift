import XCTest

/// Jocul într-o colecție: ieșirea salvează, oprește tot și lasă meniul liber; intrarea la loc găsește ferma cum era.
@MainActor final class ProbaColectie: XCTestCase {
    private let a = XCUIApplication()
    override func setUp() async throws { continueAfterFailure = false }
    private var map: XCUIElement { a.descendants(matching: .any).matching(identifier: "harta").firstMatch }
    private var harvested: Int { Int(map.value as? String ?? "") ?? -1 }
    private func button(_ n: String) -> XCUIElement { a.buttons[n].firstMatch }
    private func at(_ x: Double, _ y: Double) -> XCUICoordinate { let f = a.frame; return a.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: f.midX + x, dy: f.midY + y)) }
    private func photo(_ n: String) { let s = XCTAttachment(screenshot: a.screenshot()); s.name = n; s.lifetime = .keepAlways; add(s) }
    private func launch() { a.launch(); XCTAssertTrue(button("Open farm").waitForExistence(timeout: 90), "Meniul colecției nu a apărut") }
    private func enter(_ n: String) { let b = button(n); XCTAssertTrue(b.waitForExistence(timeout: 20), "Lipsește „\(n)”"); b.tap(); XCTAssertTrue(map.waitForExistence(timeout: 60), "Jocul nu s-a deschis"); sleep(3) }
    private func left() { XCTAssertTrue(button("Open farm").waitForExistence(timeout: 20), "Jocul nu s-a întors la meniul colecției"); XCTAssertFalse(map.exists); XCTAssertEqual(a.state, .runningForeground) }
    private func state() -> [Double] { let t = a.descendants(matching: .any).matching(identifier: "stare").firstMatch; XCTAssertTrue(t.waitForExistence(timeout: 20)); return t.label.split(separator: ";").compactMap { Double($0) } }

    func testFermaRamaneDupaIesire() {
        launch(); enter("Open farm"); let was = max(0, harvested); at(0, 9).tap(); let sickle = button("Sickle"); XCTAssertTrue(sickle.waitForExistence(timeout: 12)); sickle.tap(); sleep(1)
        at(0, 9).press(forDuration: 0.1, thenDragTo: at(40, 34)); at(-20, 22).press(forDuration: 0.1, thenDragTo: at(20, 47)); sleep(3)
        let n = harvested; XCTAssertGreaterThan(n, was, "Nu s-a recoltat nimic"); if button("Close").exists { button("Close").tap(); sleep(1) }
        photo("colectie joc"); let exit = button("Exit game"); XCTAssertTrue(exit.waitForExistence(timeout: 12), "Lipsește ieșirea"); exit.tap(); left(); photo("colectie meniu")
        enter("Open farm"); XCTAssertEqual(harvested, n, "Ferma s-a schimbat după ieșire și intrare")
        a.terminate(); launch(); enter("Open farm"); XCTAssertEqual(harvested, n, "Ferma s-a pierdut după închiderea bruscă a aplicației")
    }
    func testIntrariRepetate() {
        launch(); var mem: [Double] = []
        for k in 1...8 {
            enter("Open full farm"); let m = button("Menu"); XCTAssertTrue(m.waitForExistence(timeout: 12)); m.tap(); sleep(1); let b = button("Exit game")
            for _ in 0..<14 { let f = b.exists ? b.frame : .zero, h = a.frame.height; if f.midY > 80, f.midY < h - 24, !(f.minX < 60 && f.midY > h - 68) { break }; at(35, 40).press(forDuration: 0.05, thenDragTo: at(35, -15), withVelocity: .slow, thenHoldForDuration: 0.2) }
            XCTAssertTrue(b.exists, "Lipsește ieșirea din meniul jocului"); if k == 1 { photo("colectie iesire") }; b.tap(); left(); sleep(3); let s = state(); XCTAssertEqual(s.count, 3); mem.append(s[0]); XCTAssertEqual(s[2], 0, "A rămas un dosar demonstrativ")
        }
        let p = state(); sleep(8); let q = state(), idle = (q[1] - p[1]) / 8
        let t = "memorie în meniul colecției, după fiecare ieșire: \(mem.map { String(Int($0)) }.joined(separator: ", ")) MB; procesor în meniu: \(String(format: "%.2f", idle)) nuclee"; print("COLECTIE", t); let n = XCTAttachment(string: t); n.name = "colectie"; n.lifetime = .keepAlways; add(n)
        XCTAssertLessThan(idle, 0.2, t)   // memoria crește aici și din citirea ecranului de către test; se măsoară exact în scripts/proba-memorie.sh
    }
}
