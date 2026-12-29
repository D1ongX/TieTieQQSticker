// swift-tools-version: 5.7
import PackageDescription
let package = Package(
    name: "TieTieKit",
    platforms: [.iOS(.v16)],
    products: [.library(name: "TieTieKit", targets: ["TieTieKit"])],
    targets: [.target(name: "TieTieKit", resources: [.copy("Panel.html")]),
              .testTarget(name: "TieTieKitTests", dependencies: ["TieTieKit"])]
)
