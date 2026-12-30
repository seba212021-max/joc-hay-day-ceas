import Foundation

/// Salvarea fermei: scriere atomică, sumă de control, trei copii și migrare. Același format este folosit la export.
public final class SaveStore: @unchecked Sendable {
    public let folder: URL; private let q = DispatchQueue(label: "ferma.salvare", qos: .utility)
    public init(folder: URL) { self.folder = folder; try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true) }
    var main: URL { folder.appendingPathComponent("ferma.fermasave") }
    func copy(_ n: Int) -> URL { folder.appendingPathComponent("ferma.copie\(n).fermasave") }

    public enum Bad: Error { case format, checksum, newer }
    static func sum(_ d: Data) -> String { var h: UInt64 = 0xcbf29ce484222325; for b in d { h = (h ^ UInt64(b)) &* 0x100000001b3 }; return String(h, radix: 16) }
    public static func encode(_ f: Farm) throws -> Data {
        let e = JSONEncoder(); e.outputFormatting = .sortedKeys; let body = try e.encode(f)
        return Data("FERMA \(f.schema) \(sum(body))\n".utf8) + body
    }
    public static func decode(_ d: Data) throws -> Farm {
        guard let nl = d.firstIndex(of: 10), let head = String(data: d[d.startIndex..<nl], encoding: .utf8)?.split(separator: " "), head.count == 3, head[0] == "FERMA", let v = Int(head[1]) else { throw Bad.format }
        let body = Data(d[d.index(after: nl)...]); guard sum(body) == String(head[2]) else { throw Bad.checksum }; guard v <= FarmInfo.schema else { throw Bad.newer }
        return try migrate(body, from: v)
    }
    /// Câmpurile noi primesc valorile implicite: peste o fermă goală se așază ce era în salvare.
    static func migrate(_ body: Data, from v: Int) throws -> Farm {
        guard var old = try JSONSerialization.jsonObject(with: body) as? [String: Any], var base = try JSONSerialization.jsonObject(with: JSONEncoder().encode(Farm())) as? [String: Any] else { throw Bad.format }
        if v < 1 { old["coins"] = old["monede"] ?? old["coins"]; old["monede"] = nil }   // schema 0: versiunea de probă
        for (k, x) in old { if let b = base[k] as? [String: Any], let o = x as? [String: Any], ["boat", "town", "contest", "settings", "helper"].contains(k) { base[k] = b.merging(o) { $1 } } else { base[k] = x } }
        base["schema"] = FarmInfo.schema
        return try JSONDecoder().decode(Farm.self, from: JSONSerialization.data(withJSONObject: base))
    }
    /// Citește ferma; dacă fișierul curent este stricat, încearcă pe rând copiile.
    public func load() -> (farm: Farm, recovered: Bool)? { q.sync {
        for (k, u) in ([main] + (1...3).map(copy)).enumerated() { if let d = try? Data(contentsOf: u), let f = try? Self.decode(d) { return (f, k > 0) } }
        return nil
    } }
    public var hasFiles: Bool { FileManager.default.fileExists(atPath: main.path) || (1...3).contains { FileManager.default.fileExists(atPath: copy($0).path) } }
    /// Copia 1 este salvarea dinainte; copia 2 are cel puțin 10 minute, copia 3 cel puțin o zi.
    func write(_ d: Data) throws {
        let m = FileManager.default, now = Date()
        func age(_ u: URL) -> Double { ((try? m.attributesOfItem(atPath: u.path))?[.modificationDate] as? Date).map { now.timeIntervalSince($0) } ?? .infinity }
        if let cur = try? Data(contentsOf: main), (try? Self.decode(cur)) != nil {
            if let one = try? Data(contentsOf: copy(1)) { if age(copy(2)) > 600 { if let two = try? Data(contentsOf: copy(2)), age(copy(3)) > 86400 { try two.write(to: copy(3), options: .atomic) }; try one.write(to: copy(2), options: .atomic) } }
            try cur.write(to: copy(1), options: .atomic)
        }
        try d.write(to: main, options: .atomic)
    }
    public func save(_ f: Farm, wait: Bool = false) {
        let job: @Sendable () -> Void = { if let d = try? Self.encode(f) { try? self.write(d) } }
        if wait { q.sync(execute: job) } else { q.async(execute: job) }
    }
}
