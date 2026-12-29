import UIKit
import XCTest
@testable import TieTieKit

final class EntryTests: XCTestCase {
    @MainActor func testNormalAndCrowdedBars() throws {
        let bar = CGRect(x: 0, y: 0, width: 200, height: 44)
        let smile = CGRect(x: 20, y: 8, width: 28, height: 28)
        let plus = smile.offsetBy(dx: 60, dy: 0)
        let rect = try XCTUnwrap(StickerEntry.availableFrame(face: smile, plus: plus, bounds: bar))
        XCTAssertEqual(rect.midX, (smile.midX + plus.midX) / 2)
        XCTAssertFalse(rect.intersects(smile))
        XCTAssertFalse(rect.intersects(plus))
        XCTAssertNil(StickerEntry.availableFrame(face: smile, plus: plus.offsetBy(dx: -12, dy: 0), bounds: bar))
    }
}
