import Foundation

struct Sticker {
    let id = UUID().uuidString
    let pack: String
    let url: URL
    let mime: String
    var key: String { url.deletingLastPathComponent().lastPathComponent + "/" + url.lastPathComponent }
    var row: [String: String] { ["id": id, "name": url.lastPathComponent, "pack": pack] }
}

enum StickerIndex {
    enum Problem: Error { case invalidAccount, invalidDirectory }
    private static let media = ["jpg":"image/jpeg", "jpeg":"image/jpeg", "png":"image/png", "gif":"image/gif", "webp":"image/webp"]
    private static let keys: Set<URLResourceKey> = [.isDirectoryKey, .isRegularFileKey, .isSymbolicLinkKey, .fileSizeKey]

    static func root(documents: URL, account: String) throws -> URL {
        guard !account.isEmpty, account.utf8.allSatisfy({ (48...57).contains($0) }) else { throw Problem.invalidAccount }
        var folder = documents
        for part in [account, "CustomFace", "贴贴"] {
            folder = folder.appendingPathComponent(part, isDirectory: true)
            let info = try folder.resourceValues(forKeys: keys)
            guard info.isDirectory == true, info.isSymbolicLink != true else { throw Problem.invalidDirectory }
        }
        return folder
    }

    private static func children(_ folder: URL) throws -> [URL] {
        try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: Array(keys), options: [.skipsHiddenFiles])
            .sorted { $0.lastPathComponent.localizedStandardCompare($1.lastPathComponent) == .orderedAscending }
    }

    // Only immediate pack directories and their direct image files are eligible.
    static func scan(documents: URL, account: String) throws -> [Sticker] {
        let folder = try root(documents: documents, account: account)
        var result = [Sticker]()
        var labels: Set<String> = ["最近使用"]
        for pack in try children(folder) {
            guard let info = try? pack.resourceValues(forKeys: keys), info.isDirectory == true,
                  info.isSymbolicLink != true, let files = try? children(pack) else { continue }
            let name = pack.lastPathComponent
            var label = name
            while labels.contains(label) { label += " · 文件夹" }
            labels.insert(label)
            for url in files {
                guard let mime = media[url.pathExtension.lowercased()],
                      let properties = try? url.resourceValues(forKeys: keys), properties.isRegularFile == true,
                      properties.isSymbolicLink != true, (properties.fileSize ?? 0) > 0 else { continue }
                result.append(Sticker(pack: label, url: url, mime: mime))
            }
        }
        return result
    }
}
