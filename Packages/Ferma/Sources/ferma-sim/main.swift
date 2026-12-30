import FarmCore
import Foundation
setvbuf(stdout, nil, _IOLBF, 0)

// Simulatorul de economie: trei jucători-robot joacă 60 de zile. Utilizare: ferma-sim [zile]
// Utilizare pe un singur jucător, ca să ruleze în paralel: ferma-sim [zile] rar|mediu|des
// `ferma-sim salvare <fișier> [zile]` scrie o fermă jucată, folosită la teste și capturi.
if CommandLine.arguments.count > 2, CommandLine.arguments[1] == "salvare" {
    let e = Engine(Engine.newFarm(now: 1_800_000_000, seed: 8)); var b = Bot(); let n = CommandLine.arguments.count > 3 ? Int(CommandLine.arguments[3])! : 6
    for d in 0..<n { for v in 0..<8 { for k in 0..<3 { b.visit(e, now: 1_800_000_000 + Double(d) * 86400 + Double(v) * 7200 + Double(k) * 60, day: d) } } }
    try SaveStore.encode(e.farm).write(to: URL(fileURLWithPath: CommandLine.arguments[2])); print("nivel", e.farm.level); exit(0)
}
let days = CommandLine.arguments.dropFirst().first.flatMap(Int.init) ?? 60
let only = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : nil
let t0 = 1_800_000_000.0
func pad(_ s: String, _ n: Int) -> String { s + String(repeating: " ", count: max(0, n - s.count)) }
var fail = false
for (name, visits) in [("rar", 3), ("mediu", 8), ("des", 20)] where only == nil || only == name {
    let e = Engine(Engine.newFarm(now: t0, seed: UInt64(visits))); var bot = Bot(); print("== jucătorul \(name): \(visits) vizite pe zi"); var now = t0, empty = 0, reach: [Int: Double] = [:]
    for d in 0..<days {
        for v in 0..<visits {
            now = t0 + Double(d) * 86400 + (Double(v) + 0.5) * 57600 / Double(visits)
            // o vizită înseamnă câteva treceri scurte, la un minut distanță
            var did = 0; for k in 0..<(d == 0 && v == 0 ? 12 : 3) { did += bot.visit(e, now: now + Double(k) * 60, day: d) }; if did == 0 { empty += 1 }
            for l in 1...e.farm.level where reach[l] == nil { reach[l] = (now - t0) / 86400 }
        }
        if [0, 1, 2, 4, 6, 9, 14, 20, 29, 44, 59].contains(d) { print("  ziua \(pad("\(d + 1)", 3)) nivel \(pad("\(e.farm.level)", 3)) monede \(pad("\(e.farm.coins)", 8)) diamante \(pad("\(e.farm.gems)", 5)) siloz \(e.farm.siloUsed)/\(e.farm.siloCap) hambar \(e.farm.barnUsed)/\(e.farm.barnCap) zone \(e.farm.zones.count) câmpuri \(e.count("camp"))") }
    }
    let ten = reach[10] ?? 999; print("  nivelul 10 după \(String(format: "%.1f", ten)) zile; 20 după \(reach[20].map { String(format: "%.1f", $0) } ?? "–"); 34 după \(reach[34].map { String(format: "%.1f", $0) } ?? "–"); 50 după \(reach[50].map { String(format: "%.1f", $0) } ?? "–")")
    let useless = Content.shared.recipeList.filter { $0.level <= e.farm.level && bot.made[$0.item] == nil }.map(\.item)
    print("  vizite goale \(empty), plantări blocate \(bot.blocked), produse nefolosite: \(useless.joined(separator: ", "))")
    if empty > 0 || bot.blocked > 0 { fail = true }; if name == "mediu" && !(1...3).contains(ten) { fail = true }
}
print(fail ? "REZULTAT: în afara țintelor" : "REZULTAT: în ținte"); exit(fail ? 1 : 0)
