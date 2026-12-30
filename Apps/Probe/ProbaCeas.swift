import XCTest
final class ProbaCeas: XCTestCase {
    func testPorneste() { let a = XCUIApplication(); a.launch(); XCTAssertTrue(a.wait(for: .runningForeground, timeout: 60)) }
}
