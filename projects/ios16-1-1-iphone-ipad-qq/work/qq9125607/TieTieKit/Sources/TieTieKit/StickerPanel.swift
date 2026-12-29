import Foundation
import WebKit

// Expose only indexed images by transient identifiers. Never accept a path from the page.
@MainActor final class ImageSource: NSObject, WKURLSchemeHandler {
    var items = [String: Sticker]()
    private var pending = [ObjectIdentifier: UUID]()

    func reset() {
        items.removeAll()
    }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url, url.host == "image", let item = items[url.lastPathComponent] else {
            task.didFailWithError(URLError(.fileDoesNotExist))
            return
        }
        let key = ObjectIdentifier(task as AnyObject)
        let ticket = UUID()
        pending[key] = ticket
        DispatchQueue.global(qos: .userInitiated).async {
            let data = try? Data(contentsOf: item.url, options: .mappedIfSafe)
            DispatchQueue.main.async { [weak self] in
                guard let self, self.pending[key] == ticket else { return }
                self.pending.removeValue(forKey: key)
                guard let data, self.items[item.id] != nil else {
                    task.didFailWithError(URLError(.cannotOpenFile))
                    return
                }
                task.didReceive(URLResponse(url: url, mimeType: item.mime, expectedContentLength: data.count, textEncodingName: nil))
                task.didReceive(data)
                task.didFinish()
            }
        }
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {
        pending.removeValue(forKey: ObjectIdentifier(task as AnyObject))
    }
}

@MainActor private final class MessageRelay: NSObject, WKScriptMessageHandler {
    weak var owner: StickerPanel?
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, message.name == "tie", let identifier = message.body as? String else { return }
        owner?.receive(identifier)
    }
}

/// Create a separate instance for each signed-in account and discard it at logout.
@MainActor public final class StickerPanel: NSObject, WKNavigationDelegate {
    public let view: WKWebView
    public let account: String
    /// The host decides how to deliver a file. Report success once on the main thread.
    public var onPick: ((URL, @escaping (Bool) -> Void) -> Void)?
    private let source = ImageSource()
    private let relay = MessageRelay()
    private let documents: URL
    private var loaded = false
    private var detached = false
    private var requests = Set<UUID>()

    /// A detached panel must be discarded. It cannot deliver a late tap to a new chat.
    public func invalidate() {
        detached = true
        generation = UUID()
        requests.removeAll()
        onPick = nil
        relay.owner = nil
        source.reset()
        view.stopLoading()
    }
    private var generation = UUID()
    private var historyKey: String { "TieTie.packs.recent." + account }
    private let queue = DispatchQueue(label: "TieTie.index", qos: .userInitiated)

    public init?(account: String) {
        guard !account.isEmpty, account.utf8.allSatisfy({ (48...57).contains($0) }),
              let root = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first,
              let page = Bundle.module.url(forResource: "Panel", withExtension: "html"),
              let html = try? String(contentsOf: page, encoding: .utf8) else { return nil }
        documents = root
        self.account = account
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .nonPersistent()
        config.setURLSchemeHandler(source, forURLScheme: "tietie")
        config.userContentController.add(relay, name: "tie")
        view = WKWebView(frame: .zero, configuration: config)
        super.init()
        relay.owner = self
        view.navigationDelegate = self
        view.scrollView.isScrollEnabled = false
        view.loadHTMLString(html, baseURL: nil)
    }

    public func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        loaded = true
        refresh()
    }

    public func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        loaded = false
        webView.reload()
    }

    public func refresh() {
        guard loaded, !detached else { return }
        let current = UUID()
        generation = current
        let user = account, root = documents
        queue.async {
            let index = try? StickerIndex.scan(documents: root, account: user)
            DispatchQueue.main.async { [weak self] in
                guard let self, current == self.generation else { return }
                let entries = index ?? []
                self.source.reset()
                var ids = [String:String]()
                for entry in entries {
                    self.source.items[entry.id] = entry
                    ids[entry.key] = entry.id
                }
                let history = UserDefaults.standard.stringArray(forKey: self.historyKey) ?? []
                let recent = history.compactMap { ids[$0] }
                let payload: [String:Any] = ["rows":entries.map { $0.row }, "ids":recent,
                                             "notice":index == nil ? "无法读取当前账号的 CustomFace/贴贴 文件夹" : ""]
                self.run("loadIndex(rows, ids, notice)", payload)
            }
        }
    }

    private func run(_ script: String, _ args: [String: Any]) {
        view.callAsyncJavaScript(script, arguments: args, in: nil, in: .page, completionHandler: nil)
    }

    fileprivate func receive(_ id: String) {
        guard !detached else { return }
        if id == "reload" { refresh(); return }
        guard let item = source.items[id] else { return }
        guard let onPick else {
            run("toast(message)", ["message":"尚未连接聊天发送功能"])
            return
        }
        let request = UUID()
        requests.insert(request)
        onPick(item.url) { [weak self] ok in
            DispatchQueue.main.async {
                guard let self, !self.detached, self.requests.remove(request) != nil else { return }
                if ok {
                    var history = UserDefaults.standard.stringArray(forKey: self.historyKey) ?? []
                    history.removeAll { $0 == item.key }
                    history.insert(item.key, at: 0)
                    UserDefaults.standard.set(Array(history.prefix(40)), forKey: self.historyKey)
                }
                if self.source.items[id] != nil {
                    self.run("result(id, ok)", ["id":id, "ok":ok])
                } else if ok { self.refresh() }
            }
        }
    }
}
