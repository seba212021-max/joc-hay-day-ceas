import XCTest
@testable import FarmCore
final class InfoTests: XCTestCase { func testVersion() { XCTAssertFalse(FarmInfo.version.isEmpty) } }
