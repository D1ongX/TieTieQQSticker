import UIKit

/// A plain overlay sibling. Do not add this button as an arranged subview.
@MainActor public final class StickerEntry {
    public let button = UIButton(type: .system)
    public var toggle: (() -> Void)?
    private weak var face: UIView?
    private weak var plus: UIView?
    private weak var host: UIView?

    public init(toolbar: UIView, face: UIView, plus: UIView) {
        self.host = toolbar
        self.face = face
        self.plus = plus
        button.accessibilityLabel = "本地贴纸包"
        let image = UIGraphicsImageRenderer(size: CGSize(width: 23, height: 23)).image { ctx in
            let g = ctx.cgContext
            g.setStrokeColor(UIColor.black.cgColor)
            g.setLineWidth(1.7)
            g.setLineJoin(.round)
            g.setLineCap(.round)
            g.move(to: CGPoint(x: 6, y: 2.5))
            g.addLine(to: CGPoint(x: 17, y: 2.5))
            g.addQuadCurve(to: CGPoint(x: 20.5, y: 6), control: CGPoint(x: 20.5, y: 2.5))
            g.addLine(to: CGPoint(x: 20.5, y: 13))
            g.addLine(to: CGPoint(x: 13, y: 20.5))
            g.addLine(to: CGPoint(x: 6, y: 20.5))
            g.addQuadCurve(to: CGPoint(x: 2.5, y: 17), control: CGPoint(x: 2.5, y: 20.5))
            g.addLine(to: CGPoint(x: 2.5, y: 6))
            g.addQuadCurve(to: CGPoint(x: 6, y: 2.5), control: CGPoint(x: 2.5, y: 2.5))
            g.move(to: CGPoint(x: 13, y: 20.5))
            g.addLine(to: CGPoint(x: 13, y: 16))
            g.addQuadCurve(to: CGPoint(x: 16, y: 13), control: CGPoint(x: 13, y: 13))
            g.addLine(to: CGPoint(x: 20.5, y: 13))
            for x in [7,13] {
                g.move(to: CGPoint(x: CGFloat(x), y: 7))
                g.addLine(to: CGPoint(x: CGFloat(x), y: 8))
            }
            g.move(to: CGPoint(x: 7, y: 12))
            g.addQuadCurve(to: CGPoint(x: 11, y: 12.5), control: CGPoint(x: 8, y: 14))
            g.strokePath()
        }
        button.setImage(image.withRenderingMode(.alwaysTemplate), for: .normal)
        button.addAction(UIAction { [weak self] _ in self?.toggle?() }, for: .touchUpInside)
        toolbar.addSubview(button)
        layout()
    }

    /// Recalculate after host layout and rotation. Never move or resize host controls.
    public func layout() {
        button.isHidden = true
        guard let host, let face, let plus, face.isDescendant(of: host), plus.isDescendant(of: host),
              !face.isHidden, !plus.isHidden else { return }
        let a = face.convert(face.bounds, to: host)
        let b = plus.convert(plus.bounds, to: host)
        guard let rect = Self.availableFrame(face: a, plus: b, bounds: host.bounds) else { return }
        button.frame = rect
        button.isHidden = false
        host.bringSubviewToFront(button)
    }

    /// A screenshot reveals ink, not touch bounds. Respect both rectangles supplied by the host.
    static func availableFrame(face: CGRect, plus: CGRect, bounds: CGRect) -> CGRect? {
        let distance = plus.midX - face.midX
        let gap = plus.minX - face.maxX
        let width = min(34, min(gap, distance / 2))
        guard width >= 24, bounds.height >= 24, !face.isEmpty, !plus.isEmpty else { return nil }
        let height = min(44, bounds.height)
        let target = face.midX + min(34, distance / 2) - width / 2
        let x = min(max(target, face.maxX), plus.minX - width)
        let y = min(max(face.midY - height / 2, bounds.minY), bounds.maxY - height)
        let rect = CGRect(x: x, y: y, width: width, height: height)
        guard bounds.contains(rect), rect.minX >= face.maxX, rect.maxX <= plus.minX else { return nil }
        return rect
    }

    public func detach() {
        button.removeFromSuperview()
        toggle = nil
    }
}
