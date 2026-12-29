import UIKit
import WebKit

/// Mount on the chat column's existing, non-scrolling container. No constraints
/// or insets are installed on the conversation, composer, or keyboard.
@MainActor public final class StickerPopover: NSObject, UIGestureRecognizerDelegate {
    public let panel: StickerPanel
    public let entry: StickerEntry
    public private(set) var isPresented = false
    private weak var canvas: UIView?
    private let card = UIView()
    private let grip = UIView()
    private let line = UIView()
    private let outside = UITapGestureRecognizer()
    private var fraction = CGPoint(x: 1, y: 1)
    private var origin = CGPoint.zero
    private var region = CGRect.zero
    private let margin: CGFloat = 9

    /// canvas is a non-scrolling ancestor. Pass the visible message rectangle
    /// in canvas coordinates to layout(in:) after each host layout pass.
    public init(canvas: UIView, panel: StickerPanel, entry: StickerEntry) {
        self.canvas = canvas
        self.panel = panel
        self.entry = entry
        super.init()
        card.backgroundColor = .systemBackground
        card.layer.cornerRadius = 15
        card.layer.cornerCurve = .continuous
        card.layer.shadowColor = UIColor.black.cgColor
        card.layer.shadowRadius = 12
        card.layer.shadowOpacity = 0.16
        card.layer.shadowOffset = CGSize(width: 0, height: 4)
        line.backgroundColor = .systemGray3
        line.layer.cornerRadius = 2
        grip.addSubview(line)
        grip.accessibilityLabel = "拖动贴纸浮窗"
        grip.addGestureRecognizer(UIPanGestureRecognizer(target: self, action: #selector(move(_:))))
        card.addSubview(grip)
        panel.view.layer.cornerRadius = 15
        panel.view.layer.maskedCorners = [.layerMinXMaxYCorner, .layerMaxXMaxYCorner]
        panel.view.clipsToBounds = true
        card.addSubview(panel.view)
        outside.delegate = self
        outside.cancelsTouchesInView = false
        outside.addTarget(self, action: #selector(tappedOutside))
        entry.toggle = { [weak self] in self?.toggle() }
    }

    public func layout(in messageRect: CGRect) {
        entry.layout()
        guard let canvas else { return }
        region = canvas.bounds.intersection(messageRect)
        guard isPresented else { return }
        guard !region.isNull, region.width >= 245, region.height >= 215 else { dismiss(); return }
        let size = CGSize(width: min(410, region.width * (region.width <= 360 ? 0.89 : 0.82)),
                          height: min(540, region.height * 0.77))
        let travelX = max(0, region.width - size.width - 2 * margin)
        let travelY = max(0, region.height - size.height - 2 * margin)
        card.frame = CGRect(x: region.minX + margin + travelX * fraction.x,
                            y: region.minY + margin + travelY * fraction.y,
                            width: size.width, height: size.height).integral
        let width = card.bounds.width
        grip.frame = CGRect(x: 0, y: 0, width: width, height: 26)
        line.frame = CGRect(x: (width - 36) / 2, y: 11, width: 36, height: 4)
        panel.view.frame = CGRect(x: 0, y: 26, width: width, height: card.bounds.height - 26)
        canvas.bringSubviewToFront(card)
    }

    public func toggle() {
        if isPresented { dismiss(); return }
        guard let canvas, !region.isEmpty else { return }
        isPresented = true
        canvas.addSubview(card)
        canvas.addGestureRecognizer(outside)
        entry.button.isSelected = true
        layout(in: region)
    }

    public func dismiss() {
        guard isPresented else { return }
        isPresented = false
        panel.view.endEditing(true)
        canvas?.removeGestureRecognizer(outside)
        card.removeFromSuperview()
        entry.button.isSelected = false
    }

    public func detach() {
        dismiss()
        panel.invalidate()
        entry.detach()
    }

    @objc private func tappedOutside() { dismiss() }

    public func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldReceive touch: UITouch) -> Bool {
        guard gestureRecognizer === outside, let canvas, let hit = touch.view else { return false }
        let point = touch.location(in: canvas)
        return region.contains(point) && !card.frame.contains(point) && !hit.isDescendant(of: entry.button)
    }

    public func gestureRecognizer(_ recognizer: UIGestureRecognizer,
                                  shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool {
        recognizer === outside
    }

    @objc private func move(_ pan: UIPanGestureRecognizer) {
        guard let canvas, isPresented else { return }
        if pan.state == .began { origin = card.frame.origin }
        guard pan.state == .began || pan.state == .changed else { return }
        let shift = pan.translation(in: canvas)
        let dx = max(1, region.width - card.frame.width - margin * 2)
        let dy = max(1, region.height - card.frame.height - margin * 2)
        fraction.x = max(0, min(1, (origin.x + shift.x - region.minX - margin) / dx))
        fraction.y = max(0, min(1, (origin.y + shift.y - region.minY - margin) / dy))
        layout(in: region)
    }
}
