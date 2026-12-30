import FarmCore
import Observation
import SwiftUI
import WatchKit

/// O sesiune de joc: motorul, salvarea și legătura dintre scenă și ecran. Trăiește cât este deschis jocul și nu lasă nimic în urmă.
@MainActor @Observable final class Session {
    private(set) var farm: Farm
    var tray: [Tool] = []
    var held: Tool?
    var picked: Touch?
    var toast: String?
    var panel: Touch?
    @ObservationIgnored private let engine: Engine
    @ObservationIgnored private let store: SaveStore
    @ObservationIgnored private var dirty = false
    @ObservationIgnored private var saveTask: Task<Void, Never>?
    @ObservationIgnored private var clockTask: Task<Void, Never>?
    @ObservationIgnored private var toastTask: Task<Void, Never>?
    @ObservationIgnored private var lastTap = 0.0
    @ObservationIgnored private var spot = 0
    /// Scena ascultă evenimentele ca să arate animațiile.
    @ObservationIgnored var onEvents: (([FarmEvent]) -> Void)?
    @ObservationIgnored var onFocus: ((Spot) -> Void)?
    var now: Double { Date().timeIntervalSince1970 }

    init(folder: URL? = nil) {
        let base = folder ?? FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("Ferma", isDirectory: true)
        store = SaveStore(folder: base); let t = Date().timeIntervalSince1970; let old = store.load()
        engine = Engine(old?.farm ?? Engine.newFarm(now: t, seed: UInt64(t))); engine.advance(t); farm = engine.farm
        if old?.recovered == true { say("Am refăcut ferma dintr-o copie") }
    }
    func start() {
        guard clockTask == nil else { return }
        clockTask = Task { [weak self] in while !Task.isCancelled { try? await Task.sleep(for: .seconds(1)); self?.tick() } }
        tick()
    }
    /// Oprire completă: fără temporizatoare, cu salvarea scrisă pe disc înainte de întoarcere.
    func stop() { clockTask?.cancel(); clockTask = nil; saveTask?.cancel(); saveTask = nil; toastTask?.cancel(); store.save(engine.farm, wait: true); dirty = false; onEvents = nil; onFocus = nil }
    func pause() { store.save(engine.farm, wait: true); dirty = false }
    private func tick() { publish(engine.advance(now)) }
    private func publish(_ e: [FarmEvent]) {
        if farm != engine.farm { farm = engine.farm }
        guard !e.isEmpty else { return }; onEvents?(e); dirty = true
        for case .level(let n) in e { say("Nivelul \(n)!"); buzz(.success) }
        if saveTask == nil { saveTask = Task { [weak self] in try? await Task.sleep(for: .seconds(2)); guard !Task.isCancelled, let self else { return }; self.saveTask = nil; if self.dirty { self.dirty = false; self.store.save(self.engine.farm) } } }
    }
    @discardableResult func act(_ a: Action, quiet: Bool = false) -> Bool {
        switch engine.apply(a, now: now) {
        case .success(let e): publish(e); return true
        case .failure(let r): publish([]); if !quiet { say(r.text); buzz(.failure) }; return false
        }
    }
    func say(_ t: String) { toast = t; toastTask?.cancel(); toastTask = Task { [weak self] in try? await Task.sleep(for: .seconds(2.2)); if !Task.isCancelled { self?.toast = nil } } }
    /// Cel mult 12 vibrații pe secundă: la tras peste un lan întreg se simte ca o roată zimțată, nu ca un bâzâit.
    func buzz(_ k: WKHapticType) { guard farm.settings.haptics, now - lastTap > 0.08 else { return }; lastTap = now; WKInterfaceDevice.current().play(k) }

    // MARK: atingeri

    func tap(_ gx: Double, _ gy: Double) {
        let t = farm.touch(gx, gy); held = nil; tray = farm.tray(for: t, now: now); picked = tray.isEmpty ? nil : t; panel = nil
        if tray.isEmpty, t != .ground { panel = t; buzz(.click) } else if !tray.isEmpty { buzz(.click) }
    }
    func dismiss() { tray = []; picked = nil; held = nil; panel = nil }
    /// Folosește unealta într-un punct al hărții; întoarce true dacă a făcut ceva.
    @discardableResult func use(_ gx: Double, _ gy: Double) -> Bool {
        guard let h = held else { return false }; var did = false
        for a in farm.use(h, at: gx, gy, now: now) {
            if case .plant(_, let c) = a, farm.count(c) == 0 { say("Nu mai ai semințe de \(Content.shared.name(c).lowercased())"); held = nil; return did }
            if act(a, quiet: did) { did = true } else { break }
        }
        if did { buzz(.click) }; return did
    }
    var waiting: Int { farm.attention(now).count }
    func next() { let a = farm.attention(now); guard !a.isEmpty else { say("Totul e în regulă"); return }; spot = (spot + 1) % a.count; onFocus?(a[spot]); buzz(.directionUp) }
}
