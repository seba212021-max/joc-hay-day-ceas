import FermaJoc
import SwiftUI

/// Mini-colecție de probă: un meniu care deschide și închide jocul, ca într-o aplicație cu mai multe jocuri.
/// Rulează doar în simulator, la teste; nu intră în IPA.
@main struct ColectieApp: App { var body: some Scene { WindowGroup { Lista() } } }

private struct Lista: View {
    private enum Game { case farm, full }
    @State private var open: Game?
    var body: some View {
        if let open { FermaRootView(onExit: { self.open = nil }, demo: open == .full ? "plina" : nil) }
        else {
            VStack(spacing: 8) {
                Button("Open farm") { open = .farm }; Button("Open full farm") { open = .full }
                TimelineView(.periodic(from: .now, by: 1)) { _ in Text(state()).font(.footnote).accessibilityIdentifier("stare") }
            }
        }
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
