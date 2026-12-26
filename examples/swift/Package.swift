// swift-tools-version:5.9
// Each place is its own build unit, so the core builds and tests with only itself (rules 1 and 17).
import PackageDescription

let package = Package(
    name: "Lend",
    targets: [
        .target(name: "LendCore"),
        .target(name: "LendEdges", dependencies: ["LendCore"]),
        .executableTarget(name: "lend", dependencies: ["LendCore", "LendEdges"], path: "Sources/LendCommand"),
        .testTarget(name: "LendCoreTests", dependencies: ["LendCore"]),
    ]
)
