import FermaJoc
import SwiftUI

/// Mini-colecție de probă: un meniu care deschide și închide jocul, ca într-o aplicație cu mai multe jocuri.
/// Rulează doar în simulator, la teste; nu intră în IPA.
@main struct ColectieApp: App { var body: some Scene { WindowGroup { Lista() } } }

private struct Lista: View {
    private enum Game: Equatable { case farm, demo(String) }
    @State private var open: Game?
    private static func argument(_ n: String) -> String? { UserDefaults.standard.volatileDomain(forName: UserDefaults.argumentDomain)[n] as? String }
    var body: some View {
        if let open { FermaRootView(onExit: { self.open = nil }, demo: { if case .demo(let d) = open { return d }; return nil }()) }
        else {
            VStack(spacing: 8) {
                Button("Open farm") { open = .farm }; Button("Open full farm") { open = .demo("plina") }
                // „-ture 10 -scena plina”: intră și iese singură de 10 ori și notează memoria de după fiecare ieșire.
                TimelineView(.periodic(from: .now, by: 1)) { _ in Text(state()).font(.footnote).accessibilityIdentifier("stare") }
            }.task { await rounds() }
        }
    }
    @MainActor private static var done = 0, log = ""
    private func rounds() async {
        guard let n = Lista.argument("ture").flatMap(Int.init), let d = Lista.argument("scena") else { return }
        try? await Task.sleep(for: .seconds(3)); if Task.isCancelled { return }
        Lista.log += "\(Lista.done) \(state())\n"; try? Lista.log.write(to: FileManager.default.temporaryDirectory.appendingPathComponent("ture.txt"), atomically: true, encoding: .utf8)
        guard Lista.done < n else { return }; Lista.done += 1; open = .demo(d); Task { @MainActor in try? await Task.sleep(for: .seconds(5)); open = nil }
    }
    /// „memorie MB;secunde de procesor;dosare demonstrative rămase”
    private func state() -> String {
        var i = task_vm_info_data_t(), n = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<natural_t>.size), u = rusage()
        _ = withUnsafeMutablePointer(to: &i) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(n)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &n) } }
        getrusage(RUSAGE_SELF, &u); let cpu = Double(u.ru_utime.tv_sec + u.ru_stime.tv_sec) + Double(u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6
        let left = ((try? FileManager.default.contentsOfDirectory(atPath: FileManager.default.temporaryDirectory.path)) ?? []).filter { $0.hasPrefix("FermaDemo-") }.count
        return String(format: "%.0f;%.2f;%d", Double(i.phys_footprint) / 1_048_576, cpu, left)
    }
}
