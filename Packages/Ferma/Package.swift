// swift-tools-version: 5.10
import PackageDescription

// FarmCore: reguli pure, rulează și pe Linux. FermaJoc: jocul de ceas (un singur punct de intrare, FermaRootView).
// FermaTelefon: ecranul de pe iPhone. Ultimele două există doar pe platformele Apple.
var products: [Product] = [.library(name: "FarmCore", targets: ["FarmCore"])]
var targets: [Target] = [
    .target(name: "FarmCore", resources: [.process("Resources")]),
    .executableTarget(name: "ferma-sim", dependencies: ["FarmCore"]),
    .testTarget(name: "FarmCoreTests", dependencies: ["FarmCore"], resources: [.copy("Fixtures")]),
]
#if os(macOS)
products += [
    .library(name: "FermaJoc", targets: ["FermaJoc"]),
    .library(name: "FermaTelefon", targets: ["FermaTelefon"]),
]
targets += [
    .target(name: "FermaJoc", dependencies: ["FarmCore"], resources: [.copy("Resources/Arta"), .copy("Resources/Sunete")]),
    .target(name: "FermaTelefon", dependencies: ["FarmCore"]),
]
#endif

let package = Package(
    name: "Ferma",
    platforms: [.iOS(.v17), .watchOS(.v10), .macOS(.v14)],
    products: products,
    targets: targets
)
