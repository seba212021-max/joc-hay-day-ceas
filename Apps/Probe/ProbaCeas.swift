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
    private func seen(_ n: String..., t: Double = 12) -> Bool { a.descendants(matching: .any).matching(NSCompoundPredicate(orPredicateWithSubpredicates: n.map { NSPredicate(format: "label CONTAINS %@", $0) })).firstMatch.waitForExistence(timeout: t) }
    private func photo(_ n: String) { let s = XCTAttachment(screenshot: a.screenshot()); s.name = n; s.lifetime = .keepAlways; add(s) }
    private var harvested: Int { Int(map.value as? String ?? "") ?? 0 }

    /// La fiecare pas camera aduce lucrul arătat în mijloc, iar un câmp vecin este la (±20, 13) puncte.
    /// La o cădere rămâne imaginea ecranului și lista elementelor de pe el.
    private var caught = false
    override func record(_ issue: XCTIssue) { if caught { super.record(issue); return }; caught = true; photo("la cădere " + name.filter { $0.isLetter }.suffix(14)); tree("arbore la cădere"); super.record(issue) }
    private func tree(_ n: String) { let t = XCTAttachment(string: a.debugDescription); t.name = n; t.lifetime = .keepAlways; add(t) }
    /// Prima atingere de după închiderea unui meniu trebuie să meargă.
    func testDupaInchidere() {
        start("plina"); press("Meniu"); press("Hambar"); sleep(1); press("Închide"); sleep(2); photo("inchis 1"); tree("arbore după închidere")
        button("Meniu").tap(); sleep(2); photo("inchis 2"); let first = button("Magazin").exists
        if !first { button("Meniu").tap(); sleep(2); photo("inchis 3") }; XCTAssertTrue(first, "Prima atingere s-a pierdut; a doua: \(button("Magazin").exists)")
    }
    func testTutorialul() {
        start("start")
        func sweep() { at(0, 9).press(forDuration: 0.1, thenDragTo: at(40, 34)); at(-20, 22).press(forDuration: 0.1, thenDragTo: at(20, 47)) }
        at(0, 9).tap(); press("Seceră"); sleep(1); photo("tutorial 1"); sweep(); photo("tutorial 2"); XCTAssertTrue(seen("Alege grâul", "pământul gol"), "Recolta nu s-a încheiat"); sleep(2)   // tava cu semințe se deschide singură
        if !button("Grâu").exists { at(0, 9).tap() }; press("Grâu"); sweep(); photo("tutorial 3"); XCTAssertTrue(seen("cuptorul"), "Semănatul nu s-a încheiat"); sleep(2)
        at(0, 0).tap(); press("Produ Pâine de casă"); photo("tutorial 4"); if button("Închide").waitForExistence(timeout: 3) { button("Închide").tap() }; XCTAssertTrue(seen("găinile"), "Pâinea nu s-a pus la copt"); sleep(2)
        at(0, 9).tap(); let feed = a.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Grăun'")).firstMatch; XCTAssertTrue(feed.waitForExistence(timeout: 10)); feed.tap(); at(-6, 4).press(forDuration: 0.1, thenDragTo: at(10, 14))
        XCTAssertTrue(seen("Atinge găinile", t: 200), "Ouăle nu au apărut"); photo("tutorial 5"); sleep(2)
        at(0, 9).tap(); press("Coș"); at(-6, 4).press(forDuration: 0.1, thenDragTo: at(10, 14))
        if seen("Nivel nou") { photo("tutorial 6"); press("Închide"); sleep(1) }; if button("Închide").exists { button("Închide").tap() }; XCTAssertTrue(button("Meniu").waitForExistence(timeout: 15), "Tutorialul nu s-a încheiat")
    }
    func testTragePesteNouaCampuri() {
        start("culturi"); let was = harvested   // harta pornește de la celula (18, 18); un pas în x este (19,8; 12,7) puncte, un pas în y (-19,8; 12,7)
        at(0, 63).tap(); press("Seceră"); sleep(1); photo("lan 1")   // levănțica din (20, 20) ajunge la (0, 9)
        for (p, q) in [((20.0, -3.0), (-74.0, 57.0)), ((40.0, 9.0), (-40.0, 60.0)), ((59.0, 22.0), (20.0, 47.0))] { at(p.0, p.1).press(forDuration: 0.1, thenDragTo: at(q.0, q.1)); sleep(1) }
        photo("lan 2"); XCTAssertGreaterThanOrEqual(harvested - was, 9, "Prea puține câmpuri recoltate")
        if button("Închide").exists { button("Închide").tap() }; XCUIDevice.shared.rotateDigitalCrown(delta: -1.5, velocity: 1); sleep(1); photo("coroana"); XCTAssertTrue(button("Meniu").waitForExistence(timeout: 10))
    }
    /// Derulează până când butonul stă în zona liberă: sus atingerile merg la ceasul sistemului, iar în stânga jos este „Închide”.
    private func reveal(_ b: XCUIElement) {
        for _ in 0..<14 { let f = b.exists ? b.frame : .zero, h = a.frame.height
            if f.midY > 80, f.midY < h - 24, !(f.minX < 60 && f.midY > h - 68) { return }
            let up = f == .zero || f.midY >= h - 68; at(35, up ? 40 : -10).press(forDuration: 0.05, thenDragTo: at(35, up ? -15 : 40), withVelocity: .slow, thenHoldForDuration: 0.2) }
    }
    func testFiecareMeniu() {
        start("plina")
        for (n, title) in [("Magazin", "Magazin"), ("Hambar", "Hambar"), ("Siloz", "Siloz"), ("Comenzi", "Comenzi"), ("Tarabă", "Taraba"), ("Ziar", "Foaia Satului"), ("Vizitatori", "Vizitatori"), ("Roată", "Roata"), ("Realizări", "Realizări"), ("Prieteni", "Prieteni"), ("Ajutor", "Miron ajută"), ("Barcă", "Barca"), ("Întrecere", "Întrecere"), ("Mină", "Mina veche"), ("Pescuit", "Pescuit"), ("Sat", "Satul"), ("Setări", "Setări")] {
            press("Meniu"); XCTAssertTrue(seen("Ferma mea"), "Meniul nu s-a deschis"); sleep(1); let b = button(n); reveal(b); XCTAssertTrue(b.exists, "Lipsește meniul „\(n)”"); b.tap()
            let open = NSPredicate(format: "exists == false"), gone = XCTNSPredicateExpectation(predicate: open, object: a.descendants(matching: .any).matching(NSPredicate(format: "label == 'Ferma mea'")).firstMatch); XCTAssertEqual(XCTWaiter.wait(for: [gone], timeout: 10), .completed, "„\(n)” nu s-a deschis"); XCTAssertTrue(seen(title), "„\(n)” a deschis alt meniu")
            sleep(1); photo("meniu " + n); if n == "Magazin" { for t in ["Clădiri", "Pomi", "Decor", "Unelte"] { press(t); sleep(1); photo("magazin " + t) } }; press("Închide"); XCTAssertTrue(button("Meniu").waitForExistence(timeout: 10), "„\(n)” nu s-a închis")
        }
    }
}
