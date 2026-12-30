import Foundation

public enum FarmInfo { public static let version = "0.1.0", schema = 1 }

public struct Item: Codable, Identifiable { public let id, name, kind: String; public let level, price, xp: Int
    /// Culturile și fructele stau în siloz, restul în hambar.
    public var inSilo: Bool { kind == "cultura" || kind == "fruct" } }
public struct CropInfo: Codable { public let item: String; public let level: Int; public let seconds: Double; public let xp: Int }
public struct TreeInfo: Codable { public let id, name, item: String; public let level: Int; public let seconds: Double; public let cost, fruits, harvests, xp: Int }
public struct AnimalInfo: Codable { public let id, name: String; public let level: Int; public let product: String; public let seconds: Double; public let capacity, cost: Int; public let feed: String; public let xp, w, h: Int }
public struct BuildingInfo: Codable { public let id, name: String; public let level, cost: Int; public let buildSeconds: Double; public let slots, maxSlots, w, h: Int }
public struct Recipe: Codable { public let item, building: String; public let level: Int; public let seconds: Double; public let needs: [String: Int]; public let count, xp: Int }
public struct Levels: Codable { public let xp, plots, orders, pens: [Int] }
public struct Rules: Codable {
    public let startCoins, startGems, storage, storageStep, seedPriceFactor: Int; public let topFactor: Double
    public let siloMaterials, barnMaterials, landMaterials: [String]
    public let dropHarvest, dropAnimal, dropTruck, dropBoat, gemSeconds: Double; public let masteryHours: [Double]
    public let tutorialSpeed, adSeconds, newspaperSeconds, visitorSeconds, boatSeconds, boatRest, helperRest, chestSeconds: Double
    public let startItems, features: [String: Int]
}
public struct ZoneInfo: Codable { public let id: String; public let x, y, w, h, level, need, coins: Int; public let name: String }
public struct Obstacle: Codable { public let x, y: Int; public let kind, zone: String }
public struct ObstacleKind: Codable { public let name, tool: String; public let xp: Int }
public struct StartThing: Codable { public let kind: String; public let x, y: Int }
public struct Land: Codable { public let zones: [ZoneInfo]; public let obstacles: [Obstacle]; public let obstacleKinds: [String: ObstacleKind]; public let start: [StartThing]; public let sizes: [String: [Int]] }
public struct DecorInfo: Codable { public let id, name: String; public let level, coins, coupons, w, h: Int }
public struct PetInfo: Codable { public let id, name: String; public let level, coupons: Int; public let seconds: Double; public let xp: Int }
public struct DecorFile: Codable { public let decor: [DecorInfo]; public let pets: [PetInfo] }
public struct ServiceInfo: Codable { public let id, name: String; public let level, coins: Int; public let seconds: Double; public let goods: [String]; public let seats: Int }
public struct Person: Codable { public let id, name: String }
public struct TownFile: Codable { public let services: [ServiceInfo]; public let people: [Person]; public let villages: [String] }
public struct AchievementInfo: Codable { public let id, name, counter: String; public let goals: [Int] }

/// Toate datele jocului, citite o singură dată din fișierele JSON ale modulului.
public final class Content: @unchecked Sendable {
    public static let shared = Content()
    public let items: [String: Item], itemList: [Item], crops: [String: CropInfo], cropList: [CropInfo], trees: [String: TreeInfo], treeList: [TreeInfo]
    public let animals: [String: AnimalInfo], animalList: [AnimalInfo], buildings: [String: BuildingInfo], buildingList: [BuildingInfo]
    public let recipes: [String: Recipe], recipeList: [Recipe], levels: Levels, rules: Rules, land: Land
    public let decor: [String: DecorInfo], decorList: [DecorInfo], pets: [String: PetInfo], petList: [PetInfo], town: TownFile, achievements: [AchievementInfo]
    private init() {
        func read<T: Decodable>(_ n: String) -> T {
            guard let u = Bundle.module.url(forResource: n, withExtension: "json"), let d = try? Data(contentsOf: u) else { fatalError("Lipsește \(n).json") }
            do { return try JSONDecoder().decode(T.self, from: d) } catch { fatalError("\(n).json: \(error)") }
        }
        func dict<T>(_ a: [T], _ k: (T) -> String) -> [String: T] { Dictionary(uniqueKeysWithValues: a.map { (k($0), $0) }) }
        itemList = read("produse"); items = dict(itemList) { $0.id }; cropList = read("culturi"); crops = dict(cropList) { $0.item }
        treeList = read("pomi"); trees = dict(treeList) { $0.id }; animalList = read("animale"); animals = dict(animalList) { $0.id }
        buildingList = read("cladiri"); buildings = dict(buildingList) { $0.id }; recipeList = read("retete"); recipes = dict(recipeList) { $0.item }
        levels = read("niveluri"); rules = read("reguli"); land = read("teren"); let d: DecorFile = read("decor")
        decorList = d.decor; decor = dict(decorList) { $0.id }; petList = d.pets; pets = dict(petList) { $0.id }; town = read("sat"); achievements = read("realizari")
    }
    public func name(_ id: String) -> String { items[id]?.name ?? buildings[id]?.name ?? animals[id]?.name ?? trees[id]?.name ?? decor[id]?.name ?? pets[id]?.name ?? id }
    public func price(_ id: String) -> Int { items[id]?.price ?? 1 }
    public func topPrice(_ id: String, _ n: Int = 1) -> Int { max(1, Int((Double(price(id) * n) * rules.topFactor).rounded(.down))) }
    public func size(kind: String, ref: String) -> (Int, Int) {
        switch kind {
        case "cladire": let b = buildings[ref]; return (b?.w ?? 2, b?.h ?? 2)
        case "tarc": let a = animals[ref]; return (a?.w ?? 3, a?.h ?? 3)
        case "decor": let d = decor[ref]; return (d?.w ?? 1, d?.h ?? 1)
        default: let s = land.sizes[kind] ?? [1, 1]; return (s[0], s[1])
        }
    }
    public func feature(_ f: String) -> Int { rules.features[f] ?? 1 }
    public func level(xp: Int) -> Int { max(1, levels.xp.lastIndex { xp >= $0 }.map { $0 + 1 } ?? 1) }
    /// Tot ce se deblochează la un nivel, pentru ecranul de nivel nou.
    public func unlocks(at n: Int) -> [String] {
        itemList.filter { $0.level == n && !["material", "unealta"].contains($0.kind) }.map(\.id) + buildingList.filter { $0.level == n }.map(\.id) + animalList.filter { $0.level == n }.map(\.id)
            + treeList.filter { $0.level == n }.map(\.id) + decorList.filter { $0.level == n }.map(\.id) + petList.filter { $0.level == n }.map(\.id)
    }
}

/// Generator determinist, salvat odată cu ferma, ca testele să fie repetabile.
public struct Dice: Codable, Equatable {
    var s: UInt64
    public init(_ seed: UInt64) { s = seed }
    public mutating func next() -> UInt64 { s &+= 0x9E3779B97F4A7C15; var z = s; z = (z ^ (z >> 30)) &* 0xBF58476D1CE4E5B9; z = (z ^ (z >> 27)) &* 0x94D049BB133111EB; return z ^ (z >> 31) }
    public mutating func unit() -> Double { Double(next() >> 11) / 9007199254740992 }
    public mutating func int(_ r: ClosedRange<Int>) -> Int { r.lowerBound + Int(next() % UInt64(r.upperBound - r.lowerBound + 1)) }
    public mutating func chance(_ p: Double) -> Bool { unit() < p }
    public mutating func pick<T>(_ a: [T]) -> T? { a.isEmpty ? nil : a[Int(next() % UInt64(a.count))] }
    public mutating func weighted<T>(_ a: [(T, Double)]) -> T? {
        let t = a.reduce(0) { $0 + max(0, $1.1) }; if t <= 0 { return a.first?.0 }
        var r = unit() * t; for (v, w) in a { r -= max(0, w); if r <= 0 { return v } }; return a.last?.0
    }
}
