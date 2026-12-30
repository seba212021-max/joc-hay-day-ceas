import Foundation

/// Geometria ecranului, fără SpriteKit, ca să poată fi testată oriunde.
/// Celula (x, y) are colțul de sus în (x, y); x coboară spre dreapta, y coboară spre stânga. Punctele hărții cresc spre dreapta și în jos.
public struct Iso {
    /// Jumătățile rombului unei celule, în pixeli de imagine la zoom maxim.
    public static let halfW = 64.0, halfH = 41.0
    public static func point(_ x: Double, _ y: Double) -> (x: Double, y: Double) { ((x - y) * halfW, (x + y) * halfH) }
    public static func cell(_ px: Double, _ py: Double) -> (x: Double, y: Double) { let a = px / halfW, b = py / halfH; return ((a + b) / 2, (b - a) / 2) }
    public static func tile(_ px: Double, _ py: Double) -> (Int, Int) { let c = cell(px, py); return (Int(c.x.rounded(.down)), Int(c.y.rounded(.down))) }
    /// Celulele atinse de degetul care se mișcă între două puncte: nicio parcelă nu se sare, oricât de repede treci.
    public static func path(from a: (x: Double, y: Double), to b: (x: Double, y: Double)) -> [(Int, Int)] {
        let n = max(1, Int((hypot(b.x - a.x, b.y - a.y) / 12).rounded(.up))); var out: [(Int, Int)] = []
        for i in 0...n { let t = Double(i) / Double(n), c = tile(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t); if out.last.map({ $0 != c }) ?? true { out.append(c) } }
        return out
    }
    /// Ordinea de desen: ce este mai jos pe hartă acoperă ce este mai sus. Lucrurile mari se compară după colțul din față.
    public static func depth(x: Int, y: Int, w: Int, h: Int) -> Double { Double(x + y) + Double(w + h) / 2 + Double(x) * 0.001 }
}

/// Camera: trei trepte de zoom, centru limitat la hartă, alunecare lină și derulare la margine.
public struct Lens: Equatable {
    public static let steps = [0.42, 0.62, 0.92]
    public var x, y: Double, step = 1, zoom = Lens.steps[1]
    var vx = 0.0, vy = 0.0
    public let view: (w: Double, h: Double), world: (x0: Double, y0: Double, x1: Double, y1: Double)
    public init(x: Double, y: Double, view: (w: Double, h: Double), world: (x0: Double, y0: Double, x1: Double, y1: Double)) { self.x = x; self.y = y; self.view = view; self.world = world; clamp() }
    public static func == (a: Lens, b: Lens) -> Bool { a.x == b.x && a.y == b.y && a.zoom == b.zoom && a.step == b.step }
    public var moving: Bool { abs(vx) + abs(vy) > 1 || abs(zoom - Lens.steps[step]) > 0.002 }
    public mutating func clamp() {
        let hw = view.w / 2 / zoom, hh = view.h / 2 / zoom
        x = world.x1 - world.x0 <= hw * 2 ? (world.x0 + world.x1) / 2 : min(max(x, world.x0 + hw), world.x1 - hw)
        y = world.y1 - world.y0 <= hh * 2 ? (world.y0 + world.y1) / 2 : min(max(y, world.y0 + hh), world.y1 - hh)
    }
    /// Punct de ecran (de la stânga-sus, în pixeli) în punct de hartă.
    public func map(_ sx: Double, _ sy: Double) -> (x: Double, y: Double) { (x + (sx - view.w / 2) / zoom, y + (sy - view.h / 2) / zoom) }
    public mutating func drag(dx: Double, dy: Double) { vx = 0; vy = 0; x -= dx / zoom; y -= dy / zoom; clamp() }
    public mutating func fling(vx: Double, vy: Double) { let k = min(1, 1600 / max(1, hypot(vx, vy))); self.vx = -vx * k / zoom; self.vy = -vy * k / zoom }
    public mutating func stop() { vx = 0; vy = 0 }
    public mutating func turn(_ d: Int) -> Bool { let s = min(Lens.steps.count - 1, max(0, step + d)); defer { step = s }; return s != step }
    /// Când unealta ajunge lângă margine, harta alunecă singură. Întoarce true dacă s-a mișcat.
    public mutating func edge(_ sx: Double, _ sy: Double, dt: Double, band: Double = 56, speed: Double = 420) -> Bool {
        func push(_ v: Double, _ n: Double) -> Double { v < band ? -(1 - max(0, v) / band) : v > n - band ? 1 - max(0, n - v) / band : 0 }
        let a = push(sx, view.w), b = push(sy, view.h); if a == 0 && b == 0 { return false }
        let ox = x, oy = y; x += a * speed * dt / zoom; y += b * speed * dt / zoom; clamp(); return ox != x || oy != y
    }
    public mutating func advance(_ dt: Double) {
        let t = Lens.steps[step]; zoom += (t - zoom) * (1 - exp(-dt * 14)); if abs(t - zoom) < 0.002 { zoom = t }
        if vx != 0 || vy != 0 { x += vx * dt; y += vy * dt; let k = exp(-dt * 4.2); vx *= k; vy *= k; if abs(vx) + abs(vy) < 8 { vx = 0; vy = 0 } }
        clamp()
    }
}
