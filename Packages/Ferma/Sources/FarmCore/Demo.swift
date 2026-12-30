import Foundation

/// Ferme gata făcute pentru capturi, testul de performanță și jocul automat. Nu ating niciodată salvarea jucătorului.
public enum Demo {
    public static let names = ["start", "culturi", "ferma", "plina"]
    public static func farm(_ name: String, now: Double) -> Farm {
        var f = Engine.newFarm(now: now, seed: 7); let c = Content.shared
        let name = name == "auto" ? "plina" : name   // jocul automat rulează pe ferma cea mai încărcată
        guard name != "start", names.contains(name) else { return f }
        f.tutorial = Engine.tutorialEnd; f.coins = 4280; f.gems = 36; f.coupons = 12
        func add(_ kind: String, _ ref: String, _ x: Int, _ y: Int, _ edit: (inout Thing) -> Void = { _ in }) { var t = Thing(id: f.nextID, kind: kind, ref: ref, x: x, y: y); f.nextID += 1; edit(&t); f.things.append(t) }
        /// Pune lucrul pe cel mai apropiat loc liber.
        func near(_ kind: String, _ ref: String, _ at: (Int, Int), _ edit: (inout Thing) -> Void = { _ in }) { let s = c.size(kind: kind, ref: ref); if let p = f.spot(w: s.0, h: s.1, near: at) { add(kind, ref, p.0, p.1, edit) } }
        func field(_ x: Int, _ y: Int, _ crop: String, _ stage: Int) { add("camp", "", x, y) { t in t.crop = crop; t.start = now - Double(stage) * 9000 - 3000; t.end = stage == 3 ? now - 1 : t.start + 28500 } }
        func pen(_ a: String, _ at: (Int, Int)) { near("tarc", a, at) { t in t.animals = (0..<c.animals[a]!.capacity).map { k in Animal(start: now - 100, end: k % 3 == 2 ? nil : k % 3 == 1 ? now - 1 : now + 5000) } } }
        func level(_ n: Int) { f.xp = c.levels.xp[n - 1] + (c.levels.xp[min(n, c.levels.xp.count - 1)] - c.levels.xp[n - 1]) / 2 }
        func working(_ b: String, _ at: (Int, Int)) { near("cladire", b, at) { t in t.slots = 3; t.start = now - 9e5; t.end = now - 8e5; let r = c.recipeList.filter { $0.building == b }; if let q = r.first { t.queue = [Job(item: q.item, start: now - 60, end: now + 4000)] }; if let q = r.dropFirst().first { t.ready = [q.item] } } }
        f.items = [:]; for i in c.itemList where i.kind != "unealta" { f.items[i.id] = i.kind == "cultura" ? 9 : 2 }; f.siloUp = 8; f.barnUp = 14
        if name == "culturi" {
            level(38); f.things.removeAll { !["casa", "hambar", "siloz"].contains($0.kind) }
            let plan = [["grau", "grau", "grau", "porumb", "porumb", "porumb"], ["grau", "grau", "morcov", "morcov", "porumb", "sfecla"], ["levantica", "levantica", "morcov", "morcov", "sfecla", "sfecla"], ["levantica", "floarea", "floarea", "rosie", "rosie", "ardei"], ["dovleac", "dovleac", "floarea", "rosie", "ardei", "ardei"], ["dovleac", "cartof", "cartof", "capsuna", "capsuna", "capsuna"]]
            for (i, r) in plan.enumerated() { for (k, s) in r.enumerated() { field(18 + i, 19 + k, s, (i * 5 + k * 3) % 7 == 0 ? 2 : (i + 2 * k) % 9 == 5 ? 1 : 3) } }
            for (k, t) in c.treeList.enumerated() { for q in 0..<2 { add("pom", t.id, 16, 19 + k * 2 + q) { p in p.left = 3; p.start = now - 9000; p.end = q == 0 ? now - 1 : now + 900 } } }
            return f
        }
        if name == "ferma" {
            level(12); f.things.removeAll { $0.kind == "camp" }; for (k, s) in ["grau", "grau", "grau", "porumb", "porumb", "morcov", "grau", "grau", "porumb", "porumb", "morcov", "morcov"].enumerated() { field(19 + k % 6, 21 + k / 6, s, k % 5 == 4 ? 1 : 3) }
            for i in f.things.indices where f.things[i].kind == "tarc" { f.things[i].animals = (0..<6).map { k in Animal(start: now - 100, end: k == 2 ? nil : k % 2 == 1 ? now - 1 : now + 5000) } }
            working("moara", (22, 18)); near("decor", "d_flori", (18, 20)); near("decor", "d_felinar", (18, 19)); near("pom", "pom_mar", (18, 23)) { $0.left = 3; $0.end = now - 1 }
            return f
        }
        level(50); f.zones = c.land.zones.map(\.id); f.cleared = Array(c.land.obstacles.indices); f.boat.repaired = true; f.town.repaired = true; f.town.services = c.town.services.map(\.id)
        f.things.removeAll { $0.kind == "camp" || $0.kind == "cladire" }
        for (k, b) in c.buildingList.enumerated() { working(b.id, (17 + k % 4 * 3, 12 - k / 4 * 3)) }
        for a in c.animalList { for k in 0..<2 { pen(a.id, (13 - k * 4, 21)) } }
        for k in 0..<c.levels.plots[49] { if let p = f.spot(w: 1, h: 1, near: (20, 25)) { field(p.0, p.1, c.cropList[(p.0 / 2 + p.1 / 3 * 4) % c.cropList.count].item, k % 11 == 3 ? 1 : k % 13 == 5 ? 2 : 3) } }
        for k in 0..<12 { near("pom", c.treeList[k % 3].id, (14, 15 + k)) { $0.left = 3; $0.end = k % 4 == 0 ? now + 9000 : now - 1 } }
        for (k, d) in c.decorList.enumerated() { near("decor", d.id, (16 + k % 9, 19 + k / 9)) }
        for p in c.petList { f.pets.append(Pet(ref: p.id, hungryAt: now + 3000)) }
        return f
    }
}
