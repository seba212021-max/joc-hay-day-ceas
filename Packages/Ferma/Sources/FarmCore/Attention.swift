import Foundation

/// Unde are ferma nevoie de tine, în ordinea folosită de butonul „Ce e gata”.
public enum Spot: Equatable { case thing(Int), truck, stall, boat, visitor, chest(Int), town }
public struct Alarm: Equatable { public let at: Double; public let what: String }

extension Farm {
    public func attention(_ now: Double) -> [Spot] {
        var a: [Spot] = []
        for t in things where t.kind == "camp" && t.crop != nil && t.end <= now { a.append(.thing(t.id)); break }
        for t in things where t.kind == "tarc" && t.animals.contains(where: { $0.ready(now) }) { a.append(.thing(t.id)) }
        for t in things where t.kind == "cladire" && !t.ready.isEmpty { a.append(.thing(t.id)) }
        for t in things where t.kind == "pom" && t.left > 0 && t.end <= now { a.append(.thing(t.id)) }
        if truck == nil, orders.contains(where: { $0.readyAt <= now && has($0.needs) }) { a.append(.truck) }
        if stall.contains(where: { $0?.sold == true }) { a.append(.stall) }
        if visitors.contains(where: { count($0.item) >= $0.count }) { a.append(.visitor) }
        for k in chests.indices { a.append(.chest(k)) }
        if boat.crates.contains(where: { !$0.filled && count($0.item) >= $0.count }) { a.append(.boat) }
        if town.guests.contains(where: { $0.end.map { $0 <= now } ?? has($0.needs) }) { a.append(.town) }
        for t in things where t.kind == "camp" && t.crop == nil { a.append(.thing(t.id)); break }
        for t in things where t.kind == "tarc" && t.animals.contains(where: { $0.hungry() }) && count(Content.shared.animals[t.ref]?.feed ?? "") > 0 { a.append(.thing(t.id)) }
        for t in things where t.kind == "cladire" && t.end <= now && t.queue.isEmpty && t.ready.isEmpty && Content.shared.recipeList.contains(where: { $0.building == t.ref && $0.level <= level && has($0.needs) }) { a.append(.thing(t.id)) }
        return a
    }
    /// Momentele viitoare în care se termină ceva.
    public func alarms(after now: Double) -> [Alarm] {
        let c = Content.shared; var a: [Alarm] = []
        for t in things {
            if t.kind == "camp", let k = t.crop, t.end > now { a.append(Alarm(at: t.end, what: c.name(k))) }
            if t.kind == "pom", t.left > 0, t.end > now { a.append(Alarm(at: t.end, what: c.name(t.ref))) }
            if t.kind == "tarc", let e = t.animals.compactMap(\.end).filter({ $0 > now }).max() { a.append(Alarm(at: e, what: c.name(c.animals[t.ref]?.product ?? ""))) }
            if t.kind == "cladire" { if t.end > now { a.append(Alarm(at: t.end, what: c.name(t.ref))) }; for j in t.queue where j.end > now { a.append(Alarm(at: j.end, what: c.name(j.item))) } }
        }
        return a.sorted { $0.at < $1.at }
    }
    /// Cel mult o notificare la 30 de minute, grupată, în afara orelor de liniște. `hour` spune ora locală a unui moment.
    public func notices(after now: Double, limit: Int = 8, hour: (Double) -> Int) -> [(at: Double, text: String)] {
        guard settings.notifications else { return [] }; let all = alarms(after: now); var out: [(Double, String)] = [], from = now, i = 0
        func quiet(_ h: Int) -> Bool { let a = settings.quietFrom, b = settings.quietTo; return a == b ? false : a < b ? h >= a && h < b : h >= a || h < b }
        while i < all.count && out.count < limit {
            var at = max(all[i].at, out.isEmpty ? all[i].at : from + 1800); var guardN = 0
            while quiet(hour(at)) && guardN < 60 { at += 1800; guardN += 1 }
            var names: [String] = []; while i < all.count && all[i].at <= at { names.append(all[i].what); i += 1 }
            out.append((at, names.count == 1 ? "\(names[0]): ready!" : "\(names.count) things are ready")); from = at
        }
        return out
    }
}
