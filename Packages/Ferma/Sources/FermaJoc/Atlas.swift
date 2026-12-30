import SpriteKit

/// Un desen din atlas: textura, punctul de sprijin și mărimea lui în pixeli de hartă.
struct Art { let texture: SKTexture; let anchor: CGPoint; let size: CGSize }

/// Paginile de atlas ale modulului. Se încarcă la intrarea în joc și se eliberează odată cu scena.
@MainActor final class Atlas {
    private var pages: [SKTexture] = [], table: [String: [Double]] = [:], cache: [String: Art] = [:]
    private struct File: Decodable { let pages: [String]; let sprites: [String: [Double]] }
    static func image(_ name: String, _ ext: String) -> UIImage? { Bundle.module.url(forResource: name, withExtension: ext, subdirectory: "Arta").flatMap { UIImage(contentsOfFile: $0.path) } }
    init() {
        guard let u = Bundle.module.url(forResource: "atlas", withExtension: "json", subdirectory: "Arta"), let d = try? Data(contentsOf: u), let f = try? JSONDecoder().decode(File.self, from: d) else { return }
        table = f.sprites; pages = f.pages.map { n in Self.image(n, "png").map { SKTexture(image: $0) } ?? SKTexture() }; pages.forEach { $0.filteringMode = .linear }
    }
    var isEmpty: Bool { table.isEmpty }
    func has(_ n: String) -> Bool { table[n] != nil }
    /// Rândul din atlas: [pagina, x, y, lățime, înălțime, sprijin x, sprijin y, scară], cu originea stânga-sus.
    subscript(_ n: String) -> Art? {
        if let a = cache[n] { return a }
        guard let r = table[n], r.count == 8, pages.indices.contains(Int(r[0])) else { return nil }
        let p = pages[Int(r[0])], s = p.size(); guard s.width > 0 else { return nil }
        let t = SKTexture(rect: CGRect(x: r[1] / s.width, y: 1 - (r[2] + r[4]) / s.height, width: r[3] / s.width, height: r[4] / s.height), in: p); t.filteringMode = .linear
        let a = Art(texture: t, anchor: CGPoint(x: r[5] / r[3], y: 1 - r[6] / r[4]), size: CGSize(width: r[3] * r[7], height: r[4] * r[7])); cache[n] = a; return a
    }
    /// Cadrele unei animații: `nume.0`, `nume.1`… sau doar `nume`.
    func frames(_ n: String) -> [Art] { if let a = self[n] { return [a] }; var out: [Art] = []; while let a = self["\(n).\(out.count)"] { out.append(a) }; return out }
    func sprite(_ n: String) -> SKSpriteNode? { self[n].map { let s = SKSpriteNode(texture: $0.texture, size: $0.size); s.anchorPoint = $0.anchor; return s } }
}
