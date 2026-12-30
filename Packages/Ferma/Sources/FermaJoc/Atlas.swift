import SpriteKit
import SwiftUI

/// Un desen din atlas: textura, punctul de sprijin și mărimea lui în pixeli de hartă.
struct Art { let texture: SKTexture; let anchor: CGPoint; let size: CGSize }

/// Tabelul atlasului: unde stă fiecare desen și pe ce pagină.
struct AtlasTable {
    let pages: [String], sprites: [String: [Double]]
    private struct File: Decodable { let pages: [String]; let sprites: [String: [Double]] }
    static func url(_ name: String, _ ext: String) -> URL? { Bundle.module.url(forResource: name, withExtension: ext, subdirectory: "Arta") }
    static func image(_ name: String, _ ext: String) -> UIImage? { url(name, ext).flatMap { UIImage(contentsOfFile: $0.path) } }
    init() {
        let f = AtlasTable.url("atlas", "json").flatMap { try? Data(contentsOf: $0) }.flatMap { try? JSONDecoder().decode(File.self, from: $0) }
        pages = f?.pages ?? []; sprites = f?.sprites ?? [:]
    }
}

/// Paginile de atlas ale modulului. Fiecare pagină se încarcă la prima folosire și se eliberează odată cu scena.
@MainActor final class Atlas {
    private let table: AtlasTable; private var pages: [Int: SKTexture] = [:], cache: [String: Art] = [:], runs: [String: [Art]] = [:], owner: [ObjectIdentifier: Int] = [:]
    init(_ t: AtlasTable) { table = t }
    /// Pagina din care este decupată textura; -1 pentru terenul mare și texte.
    func sheet(_ t: SKTexture?) -> Int { t.flatMap { owner[ObjectIdentifier($0)] } ?? -1 }
    func has(_ n: String) -> Bool { table.sprites[n] != nil }
    var pageCount: Int { pages.count }
    /// Rândul din atlas: [pagina, x, y, lățime, înălțime, sprijin x, sprijin y, scară], cu originea stânga-sus.
    subscript(_ n: String) -> Art? {
        if let a = cache[n] { return a }
        guard let r = table.sprites[n], r.count == 8, let p = page(Int(r[0])) else { return nil }
        let s = p.size(); guard s.width > 0 else { return nil }
        let t = SKTexture(rect: CGRect(x: r[1] / s.width, y: 1 - (r[2] + r[4]) / s.height, width: r[3] / s.width, height: r[4] / s.height), in: p); t.filteringMode = .linear; owner[ObjectIdentifier(t)] = Int(r[0])
        let a = Art(texture: t, anchor: CGPoint(x: r[5] / r[3], y: 1 - r[6] / r[4]), size: CGSize(width: r[3] * r[7], height: r[4] * r[7])); cache[n] = a; return a
    }
    private func page(_ k: Int) -> SKTexture? {
        if let p = pages[k] { return p }; guard table.pages.indices.contains(k), let i = AtlasTable.image(table.pages[k], "png") else { return nil }
        let t = SKTexture(image: i); t.filteringMode = .linear; pages[k] = t; return t
    }
    /// Cadrele unei animații: `nume.0`, `nume.1`… sau doar `nume`.
    func frames(_ n: String) -> [Art] {
        if let r = runs[n] { return r }; if let a = self[n] { return [a] }
        var out: [Art] = []; while let a = self["\(n).\(out.count)"] { out.append(a) }; runs[n] = out; return out
    }
    func sprite(_ n: String) -> SKSpriteNode? { self[n].map { let s = SKSpriteNode(texture: $0.texture, size: $0.size); s.anchorPoint = $0.anchor; return s } }
    /// Icoană pusă în scenă, cu latura dată în pixeli de hartă.
    func icon(_ id: String, _ side: Double) -> SKSpriteNode? { sprite("i_" + id).map { $0.size = CGSize(width: side, height: side); return $0 } ?? sprite("i_ui_" + id).map { $0.size = CGSize(width: side, height: side); return $0 } }
    static func texture(_ jpg: String) -> SKTexture? { AtlasTable.image(jpg, "jpg").map { SKTexture(image: $0) } }
}

/// Icoanele din meniuri, decupate din atlas în imagini mici, ca pagina mare să nu rămână în memorie.
@MainActor final class Icons {
    private let table: AtlasTable; private var cache: [String: UIImage] = [:], page: (k: Int, image: CGImage)?
    init(_ t: AtlasTable) { table = t }
    subscript(_ id: String) -> UIImage? {
        if let i = cache[id] { return i }
        guard let n = ["i_" + id, "i_ui_" + id, "c_" + id, "fata_" + id, id, id + ".0", id + "_2"].first(where: { table.sprites[$0] != nil }), let r = table.sprites[n], r.count == 8 else { return nil }
        let k = Int(r[0]); if page?.k != k { guard table.pages.indices.contains(k), let c = AtlasTable.image(table.pages[k], "png")?.cgImage else { return nil }; page = (k, c) }
        guard let cut = page?.image.cropping(to: CGRect(x: r[1], y: r[2], width: r[3], height: r[4])) else { return nil }
        // Satul le arată la mărime întreagă.
        let big = n.hasPrefix("t_") || n.hasPrefix("gara") || n == "tren", m = min(1, (big ? 330 : 120) / max(r[3], r[4])), w = max(1, Int(r[3] * m)), h = max(1, Int(r[4] * m))
        guard let g = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        g.interpolationQuality = .high; g.draw(cut, in: CGRect(x: 0, y: 0, width: w, height: h)); guard let small = g.makeImage() else { return nil }
        let i = UIImage(cgImage: small, scale: 2, orientation: .up); cache[id] = i; return i
    }
    /// Mărimea în pixeli de hartă și punctul de sprijin pe pământ, din colțul de sus.
    func shape(_ n: String) -> (w: CGFloat, h: CGFloat, ax: CGFloat, ay: CGFloat)? { table.sprites[n].flatMap { $0.count == 8 ? (CGFloat($0[3] * $0[7]), CGFloat($0[4] * $0[7]), CGFloat($0[5] * $0[7]), CGFloat($0[6] * $0[7])) : nil } }
    /// Se apelează la închiderea unui meniu.
    func drop() { page = nil }
}
