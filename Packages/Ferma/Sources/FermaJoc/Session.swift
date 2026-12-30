import FarmCore
import Observation
import SwiftUI
import UserNotifications
import WatchKit

/// Meniurile jocului. De pe hartă ajungi la oricare prin cel mult două atingeri.
enum Panel: Equatable, Hashable {
    case menu, orders, stall, news, boat, fish, mine, town, visitors, pets, helper, wheel, contest, awards, settings, diagnostics, shop, barn, silo, level(Int), building(Int), growing(Int), pen(Int), decor(Int), zone(String), prize(String, Int), report(String)
}
/// Lucrul care se așază sau se mută pe hartă.
struct Ghost: Equatable { var kind, ref: String; var x, y: Int; var id: Int?; var ok = true }
/// Legătura cu telefonul, dată de aplicația gazdă. Jocul nu atinge direct WCSession.
@MainActor public protocol FermaLink: AnyObject {
    func send(save: Data, level: Int)
    var onRequest: (() -> Void)? { get set }
    var onSave: ((Data) -> Void)? { get set }
}

/// O sesiune de joc: motorul, salvarea și legătura dintre scenă și ecran. Trăiește cât este deschis jocul și nu lasă nimic în urmă.
@MainActor @Observable final class Session {
    private(set) var farm: Farm
    var tray: [Tool] = []
    var held: Tool?
    var picked: Touch?
    var toast: String?
    var panel: Panel?
    private(set) var ghost: Ghost?
    var fps = 60.0
    /// Degetul mută harta sau unealta: cifrele din colț se dau la o parte.
    var dragging = false
    /// Cifrele pentru ecranul de diagnostic.
    var figures = ""
    /// Fermă primită de pe telefon, care așteaptă confirmarea jucătorului.
    var incoming: Farm?
    @ObservationIgnored let table = AtlasTable()
    @ObservationIgnored private(set) lazy var icons = Icons(table)
    @ObservationIgnored let sound = SoundBox()
    @ObservationIgnored let demo: String?
    @ObservationIgnored let hour: Double?
    @ObservationIgnored var route: ((Double) -> (Double, Double))?
    @ObservationIgnored private(set) var engine: Engine
    @ObservationIgnored private let store: SaveStore
    @ObservationIgnored private weak var link: (any FermaLink)?
    @ObservationIgnored private var dirty = false
    @ObservationIgnored private var saveTask: Task<Void, Never>?
    @ObservationIgnored private var clockTask: Task<Void, Never>?
    @ObservationIgnored private var toastTask: Task<Void, Never>?
    @ObservationIgnored private var autoTask: Task<Void, Never>?
    @ObservationIgnored private var lastTap = 0.0
    @ObservationIgnored private var spot = 0
    @ObservationIgnored private var chain = 0
    @ObservationIgnored private var chainAt = 0.0
    @ObservationIgnored private var levels: [Int] = []
    /// Scena ascultă evenimentele ca să arate animațiile.
    @ObservationIgnored var onEvents: (([FarmEvent]) -> Void)?
    @ObservationIgnored var onFocus: ((Spot) -> Void)?
    var now: Double { Date().timeIntervalSince1970 }
    var day: Int { Int((now + Double(TimeZone.current.secondsFromGMT())) / 86400) }

    /// `demo` este „nume”, „nume+meniu” sau „nume+meniu+oră”; ferma demonstrativă stă într-un dosar temporar.
    init(demo: String? = nil, link: (any FermaLink)? = nil) {
        let part = demo?.split(separator: "+", omittingEmptySubsequences: false).map(String.init) ?? []; self.demo = part.first; self.link = demo == nil ? link : nil; hour = part.count > 2 ? Double(part[2]) : demo == nil ? nil : 13
        let files = FileManager.default, base = demo == nil ? files.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("Ferma", isDirectory: true) : files.temporaryDirectory.appendingPathComponent("FermaDemo-\(UUID().uuidString)", isDirectory: true)
        store = SaveStore(folder: base); let t = Date().timeIntervalSince1970; let old = store.load()
        engine = Engine(part.first.map { Demo.farm($0, now: t) } ?? old?.farm ?? Engine.newFarm(now: t, seed: UInt64(t))); engine.advance(t); farm = engine.farm
        if old?.recovered == true { say("Farm restored from a backup") }
        if part.count > 1, !part[1].isEmpty { panel = Session.named(part[1], farm) }
    }
    static func named(_ n: String, _ f: Farm) -> Panel? {
        let one: (String) -> Int? = { k in f.things.first { $0.kind == k }?.id }
        switch n {
        case "meniu": return .menu; case "comenzi": return .orders; case "taraba": return .stall; case "ziar": return .news; case "barca": return .boat; case "pescuit": return .fish; case "mina": return .mine; case "oras": return .town; case "vizitatori": return .visitors; case "prieteni": return .pets
        case "ajutor": return .helper; case "roata": return .wheel; case "intrecere": return .contest; case "realizari": return .awards; case "setari": return .settings; case "diagnostic": return .diagnostics; case "magazin": return .shop; case "hambar": return .barn; case "siloz": return .silo; case "nivel": return .level(f.level)
        case "productie": return one("cladire").map { .building($0) }; case "teren": return Content.shared.land.zones.first { !f.zones.contains($0.id) }.map { .zone($0.id) }; default: return nil }
    }

    // MARK: viață

    func start() {
        guard clockTask == nil else { return }
        link?.onRequest = { [weak self] in self?.export() }; link?.onSave = { [weak self] d in self?.offer(d) }
        clockTask = Task { [weak self] in while !Task.isCancelled { try? await Task.sleep(for: .seconds(1)); self?.tick() } }
        quietNotices(); applySound(); tick()
    }
    /// Oprire completă: fără temporizatoare, sunet sau vibrații, cu salvarea scrisă pe disc înainte de întoarcere.
    func stop() {
        pause(); toastTask?.cancel(); autoTask?.cancel(); autoTask = nil; sound.stop(); onEvents = nil; onFocus = nil; link?.onRequest = nil; link?.onSave = nil; route = nil
        if demo != nil { try? FileManager.default.removeItem(at: store.folder) }
    }
    /// Jocul iese din prim-plan.
    func pause() {
        guard clockTask != nil else { return }; clockTask?.cancel(); clockTask = nil; saveTask?.cancel(); saveTask = nil; store.save(engine.farm, wait: true); dirty = false; sound.pause(); planNotices(); if farm.tutorial >= Engine.tutorialEnd { export() }
    }
    private func tick() { publish(engine.advance(now)); if panel == nil, let n = levels.first, ghost == nil, held == nil { levels.removeFirst(); panel = .level(n); sound.play("nivel") } }
    private func publish(_ e: [FarmEvent]) {
        let was = farm.tutorial; if farm != engine.farm { farm = engine.farm }
        guard !e.isEmpty else { return }; onEvents?(e); keep()
        for x in e { hear(x); if case .level(let n) = x { levels.append(n); buzz(.success, true) } }
        if was < Engine.tutorialEnd, farm.tutorial >= Engine.tutorialEnd { say("The farm is yours!"); if demo == nil { UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { _, _ in } } }
    }
    /// Salvarea se scrie la cel mult două secunde după o schimbare.
    private func keep() {
        dirty = true
        if saveTask == nil { saveTask = Task { [weak self] in try? await Task.sleep(for: .seconds(2)); guard !Task.isCancelled, let self else { return }; self.saveTask = nil; if self.dirty { self.dirty = false; self.store.save(self.engine.farm) } } }
    }
    /// La tras peste un lan, fiecare plantă sună puțin mai sus decât cea dinainte.
    private func step() -> Int { let t = now; chain = t - chainAt < 0.7 ? min(chain + 1, 9) : 0; chainAt = t; return chain }
    private func hear(_ e: FarmEvent) {
        switch e {
        case .planted: sound.play("planteaza", 0.6, tone: step()); case .harvested: sound.play("recolta", 0.7, tone: step()); case .collected(let id, _): sound.play(farm.thing(id)?.ref ?? "aduna", 0.55); sound.play("aduna", 0.5); case .fed: sound.play("hraneste", 0.6)
        case .built, .zone: sound.play("construieste"); case .moved: sound.play("atinge"); case .coins: sound.play("moneda", 0.55); case .gems, .coupons, .star: sound.play("diamant", 0.6); case .truckLeft, .truckBack: sound.play("camion", 0.5); case .cleared, .removed: sound.play("taie", 0.7)
        case .drop(let i): say("You found: \(Content.shared.name(i))"); sound.play("diamant", 0.6)
        case .visitor: say("A visitor is here"); case .boatLeft(let full): say(full ? "The boat left full!" : "The boat has left"); sound.play("apa")
        default: break }
    }
    @discardableResult func act(_ a: Action, quiet: Bool = false) -> Bool { run(a, quiet: quiet) != nil }
    /// Aplică o acțiune și întoarce evenimentele ei; la refuz spune motivul.
    @discardableResult func run(_ a: Action, quiet: Bool = false) -> [FarmEvent]? {
        switch engine.apply(a, now: now) {
        case .success(let e): publish(e); keep(); return e
        case .failure(let r): publish([]); if !quiet { say(r.text); buzz(.failure, true); sound.play("refuz", 0.5) }; return nil
        }
    }
    func say(_ t: String) { toast = t; toastTask?.cancel(); toastTask = Task { [weak self] in try? await Task.sleep(for: .seconds(2.4)); if !Task.isCancelled { self?.toast = nil } } }
    /// Cel mult 12 vibrații pe secundă: la tras peste un lan întreg se simte ca o roată zimțată, nu ca un bâzâit.
    func buzz(_ k: WKHapticType, _ force: Bool = false) { guard farm.settings.haptics, autoTask == nil, force || now - lastTap > 0.08 else { return }; lastTap = now; WKInterfaceDevice.current().play(k) }
    func change(_ edit: (inout FarmCore.Settings) -> Void) { var s = farm.settings; edit(&s); act(.settings(s)); applySound() }
    private func applySound() { sound.effects = farm.settings.sound; sound.music = farm.settings.music; if farm.settings.sound || farm.settings.music { sound.start() } else { sound.pause() } }

    // MARK: atingeri

    func tap(_ gx: Double, _ gy: Double) {
        let t = farm.touch(gx, gy); held = nil; tray = farm.tray(for: t, now: now); picked = tray.isEmpty ? nil : t; buzz(.click); sound.play("atinge", 0.4)
        guard tray.isEmpty else { if case .thing(let id) = t { onFocus?(.thing(id)) }; return }
        switch t {
        case .ground: break
        case .chest(let k): openChest(k)
        case .locked(let z): panel = .zone(z)
        case .obstacle: break
        case .thing(let id):
            guard let q = farm.thing(id) else { return }
            switch q.kind {
            case "casa": panel = .menu; case "hambar": panel = .barn; case "siloz": panel = .silo; case "decor": panel = .decor(id); case "tarc": panel = .pen(id); case "camp", "pom": panel = .growing(id)
            case "cladire": if !q.ready.isEmpty { takeAll(id) } else { panel = .building(id) }
            default: break }
        }
    }
    /// Strânge tot ce e gata în fața clădirii.
    func takeAll(_ id: Int) { while let t = farm.thing(id), !t.ready.isEmpty { if !act(.take(id)) { break } }; sound.play("aduna") }
    func openChest(_ k: Int) { guard let e = run(.openChest(k)) else { return }; sound.play("deschide"); buzz(.success, true); for x in e { switch x { case .got(let i, let n, _): panel = .prize(i, n); case .coins(let n, _): panel = .prize("ui_moneda", n); case .gems(let n): panel = .prize("ui_diamant", n); case .coupons(let n): panel = .prize("ui_cupon", n); default: break } } }
    func dismiss() { tray = []; picked = nil; held = nil }
    func open(_ p: Panel) {
        let need: [(Panel, String)] = [(.orders, "camion"), (.stall, "taraba"), (.news, "ziar"), (.fish, "pescuit"), (.mine, "mina"), (.boat, "barca"), (.town, "oras"), (.wheel, "roata"), (.contest, "intrecere"), (.helper, "ajutor"), (.pets, "prietenos"), (.awards, "realizari"), (.visitors, "vizitatori")]
        if let f = need.first(where: { $0.0 == p })?.1, !farm.unlocked(f) { say("Unlocks at level \(Content.shared.feature(f))"); buzz(.failure, true); return }
        dismiss(); panel = p; buzz(.click); sound.play("deschide", 0.6)
    }
    func close() { panel = nil; icons.drop(); sound.play("inchide", 0.5) }
    /// Folosește unealta într-un punct al hărții; întoarce true dacă a făcut ceva.
    @discardableResult func use(_ gx: Double, _ gy: Double) -> Bool {
        guard let h = held else { return false }; var did = false
        for a in farm.use(h, at: gx, gy, now: now) {
            if case .plant(_, let c) = a, farm.count(c) == 0 { say("No \(Content.shared.name(c).lowercased()) seeds left"); held = nil; return did }
            if act(a, quiet: did) { did = true } else { break }
        }
        if did { buzz(.click); refreshTray() }; return did
    }
    /// După ce unealta și-a terminat treaba, tava se închide sau arată pasul următor.
    private func refreshTray() {
        guard let p = picked else { return }; if case .obstacle(let k) = p, farm.cleared.contains(k) { dismiss(); return }
        guard case .thing(let id) = p, let t = farm.thing(id) else { return }; let kinds = farm.things.filter { $0.kind == t.kind && ($0.kind != "tarc" || $0.id == id) }
        let left = kinds.contains { k in farm.tray(for: .thing(k.id), now: now).contains { $0 == held } }; if !left { let a = farm.tray(for: p, now: now); held = nil; tray = a; if a.isEmpty { picked = nil } }
    }
    var waiting: Int { farm.attention(now).count }
    func next() { let a = farm.attention(now); guard !a.isEmpty else { say("Everything is fine"); return }; spot = (spot + 1) % a.count; onFocus?(a[spot]); buzz(.directionUp) }

    // MARK: așezare și mutare

    func reach(_ z: ZoneInfo) -> Bool { engine.touches(z) }
    func place(_ g: Ghost) { var g = g; let s = Content.shared.size(kind: g.kind, ref: g.ref); g.ok = farm.free(x: g.x, y: g.y, w: s.0, h: s.1, ignoring: g.id); if g != ghost { ghost = g; buzz(.click) } }
    func lift(_ id: Int) {
        guard farm.unlocked("editare") else { say("Moving unlocks at level \(Content.shared.feature("editare"))"); return }
        guard let t = farm.thing(id) else { return }; dismiss(); place(Ghost(kind: t.kind, ref: t.ref, x: t.x, y: t.y, id: id)); buzz(.start, true)
    }
    func plan(_ kind: String, _ ref: String) {
        let s = Content.shared.size(kind: kind, ref: ref); guard let p = farm.spot(w: s.0, h: s.1, near: kind == "camp" ? (21, 22) : (19, 19)) else { say(Refusal.noRoom.text); return }
        panel = nil; dismiss(); place(Ghost(kind: kind, ref: ref, x: p.0, y: p.1))
    }
    func confirm() {
        guard let g = ghost else { return }; guard g.ok else { say("It doesn't fit here"); buzz(.failure, true); return }
        if let id = g.id { if act(.move(id, g.x, g.y)) { ghost = nil } } else if act(.build(g.kind, g.ref, g.x, g.y)) { ghost = nil; if g.kind == "camp", engine.count("camp") < engine.limit("camp", "") { plan("camp", "") } }
    }
    func cancel() { ghost = nil }

    // MARK: tutorial

    struct Hint { let text: String; let thing: Int?; let tool: Tool? }
    /// Pasul curent din tutorial: un text scurt și lucrul arătat cu săgeata.
    var hint: Hint? {
        guard farm.tutorial < Engine.tutorialEnd, ghost == nil else { return nil }; let t = now
        switch farm.tutorial {
        case 0: return Hint(text: held == .sickle ? "Drag over all the wheat" : tray.isEmpty ? "Tap the ripe wheat" : "Take the sickle", thing: farm.things.first { $0.kind == "camp" && $0.crop != nil }?.id, tool: .sickle)
        case 1: return Hint(text: held != nil ? "Drag over the plots" : tray.isEmpty ? "Tap the empty soil" : "Choose wheat", thing: farm.things.first { $0.kind == "camp" && $0.crop == nil }?.id, tool: .seed("grau"))
        case 2: return Hint(text: panel == nil ? "Tap the oven" : "Bake some bread", thing: farm.things.first { $0.kind == "cladire" }?.id, tool: nil)
        case 3: return Hint(text: held == .feed ? "Drag over the chickens" : tray.isEmpty ? "Tap the chickens" : "Take the feed", thing: farm.things.first { $0.kind == "tarc" }?.id, tool: .feed)
        default: let p = farm.things.first { $0.kind == "tarc" }, ready = p?.animals.contains { $0.ready(t) } == true; return Hint(text: !ready ? "The chickens are laying…" : held == .basket ? "Drag over the chickens" : tray.isEmpty ? "Tap the chickens" : "Take the basket", thing: ready ? p?.id : nil, tool: .basket)
        }
    }

    // MARK: notificări

    private static let mark = "ferma."
    private func planNotices() {
        guard demo == nil, farm.tutorial >= Engine.tutorialEnd else { return }; let t = now
        let list = farm.notices(after: t) { Calendar.current.component(.hour, from: Date(timeIntervalSince1970: $0)) }, c = UNUserNotificationCenter.current()
        for (k, n) in list.enumerated() where n.at > t + 5 { let b = UNMutableNotificationContent(); b.title = "Pocket Farm"; b.body = n.text; b.sound = .default; c.add(UNNotificationRequest(identifier: Session.mark + "\(k)", content: b, trigger: UNTimeIntervalNotificationTrigger(timeInterval: n.at - t, repeats: false))) }
    }
    /// Cât este deschis jocul nu sună nimic; se ating doar notificările fermei.
    private func quietNotices() { let ids = (0..<12).map { Session.mark + "\($0)" }, c = UNUserNotificationCenter.current(); c.removePendingNotificationRequests(withIdentifiers: ids); c.removeDeliveredNotifications(withIdentifiers: ids) }

    // MARK: telefon

    func export() { if demo == nil, let d = try? SaveStore.encode(engine.farm) { link?.send(save: d, level: farm.level) } }
    private func offer(_ d: Data) { if let f = try? SaveStore.decode(d) { incoming = f } else { say("The file received is damaged") } }
    func accept() { guard let f = incoming else { return }; incoming = nil; engine = Engine(f); engine.advance(now); farm = engine.farm; store.save(farm, wait: true); panel = nil; onEvents?([.refreshed]); say("The farm was replaced") }

    // MARK: jocul automat, pentru testul de performanță și proba lungă

    func autoplay() {
        guard autoTask == nil else { return }; var bot = Bot(), n = 0
        autoTask = Task { [weak self] in while !Task.isCancelled { try? await Task.sleep(for: .milliseconds(220)); guard let self else { return }; n += 1; self.step(n); if n % 60 == 0 { bot.visit(self.engine, now: self.now, day: self.day); self.farm = self.engine.farm; self.onEvents?([.refreshed]) } } }
    }
    private func step(_ n: Int) {
        let t = now; for q in farm.things.shuffled().prefix(12) {
            for tool in farm.tray(for: .thing(q.id), now: t) { held = tool; let s = q.size; let did = use(Double(q.x) + Double(s.0) / 2, Double(q.y) + Double(s.1) / 2); dismiss(); if did { return } }
            if q.kind == "cladire", !q.ready.isEmpty, farm.barnUsed < farm.barnCap { act(.take(q.id), quiet: true); return }
        }
        if n % 40 == 0 { panel = [.orders, .barn, .shop, .menu][n / 40 % 4] } else if n % 40 == 8 { panel = nil }
    }
}
