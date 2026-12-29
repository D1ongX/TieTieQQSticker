import Foundation
import XCTest
@testable import TieTieKit

final class DirectoryTests: XCTestCase {
    func testAccountAndDepth() throws {
        let documents = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let files = FileManager.default
        try files.createDirectory(at: documents, withIntermediateDirectories: true)
        defer { try? files.removeItem(at: documents) }
        let prefix = "101/CustomFace/贴贴/"
        func fixture(_ relative: String, empty: Bool = false) throws {
            let url = documents.appendingPathComponent(relative)
            try files.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
            try (empty ? Data() : Data([1])).write(to: url)
        }
        for ignored in ["101/CustomFace/旧包/x.png", "101/EmojiStore/x.jpg", "202/CustomFace/贴贴/猫猫/x.gif"] {
            try fixture(ignored)
        }
        XCTAssertThrowsError(try StickerIndex.scan(documents: documents, account: "101"))
        for invalid in ["", "../101", "101/..", "０１"] {
            XCTAssertThrowsError(try StickerIndex.scan(documents: documents, account: invalid))
        }
        for file in ["01 猫猫/10.gif", "01 猫猫/2.PNG", "02 狗狗/1.webp", "02 狗狗/2.jpg", "02 狗狗/3.jpeg",
                     "01 猫猫/子目录/5.gif", "01 猫猫/.隐藏.png", "01 猫猫/非图片.txt", "散图.png", ".隐藏包/x.png"] {
            try fixture(prefix + file)
        }
        try fixture(prefix + "02 狗狗/empty.png", empty: true)
        try files.createSymbolicLink(at: documents.appendingPathComponent(prefix + "链接"),
                                     withDestinationURL: documents.appendingPathComponent("101/CustomFace/旧包"))
        let items = try StickerIndex.scan(documents: documents, account: "101")
        XCTAssertEqual(items.map(\.key), ["01 猫猫/2.PNG", "01 猫猫/10.gif", "02 狗狗/1.webp", "02 狗狗/2.jpg", "02 狗狗/3.jpeg"])
        XCTAssertEqual(items.map(\.mime), ["image/png", "image/gif", "image/webp", "image/jpeg", "image/jpeg"])
        XCTAssertEqual(try StickerIndex.scan(documents: documents, account: "202").map(\.key), ["猫猫/x.gif"])
    }
}
