import XCTest

/// Aplicația de pe iPhone, cu un ceas simulat împerecheat pe care jocul este deja deschis.
@MainActor final class ProbaTelefon: XCTestCase {
    private let a = XCUIApplication()
    private func photo(_ n: String) { let s = XCTAttachment(screenshot: a.screenshot()); s.name = n; s.lifetime = .keepAlways; add(s) }
    func testEcranul() { a.launch(); XCTAssertTrue(a.navigationBars["Pocket Farm"].waitForExistence(timeout: 90)); XCTAssertTrue(a.buttons["Back up from watch"].exists); XCTAssertTrue(a.buttons["Send a farm to the watch…"].exists); sleep(2); photo("telefon ecran") }
    func testCopiaDePeCeas() {
        a.launch(); let b = a.buttons["Back up from watch"]; XCTAssertTrue(b.waitForExistence(timeout: 90))
        let on = XCTNSPredicateExpectation(predicate: NSPredicate(format: "isEnabled == true"), object: b); guard XCTWaiter.wait(for: [on], timeout: 60) == .completed else { photo("telefon fara ceas"); return XCTFail("Telefonul nu vede jocul de pe ceas") }
        b.tap(); let ok = a.alerts.firstMatch; XCTAssertTrue(ok.waitForExistence(timeout: 40), "Niciun răspuns"); photo("telefon copie"); XCTAssertTrue(ok.label.contains("The backup was saved") || a.staticTexts["The backup was saved."].exists, "Răspuns: \(ok.label)")
        ok.buttons["OK"].tap(); sleep(1); photo("telefon lista"); XCTAssertTrue(a.staticTexts.matching(NSPredicate(format: "label BEGINSWITH 'Farm 20'")).firstMatch.exists, "Copia nu este în listă")
    }
}
