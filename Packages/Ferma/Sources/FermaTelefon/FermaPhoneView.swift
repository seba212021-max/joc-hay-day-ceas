import FarmCore
import SwiftUI
import UniformTypeIdentifiers

/// Puntea spre ceas, dată de aplicația gazdă.
@MainActor public protocol FermaWatchLink: AnyObject {
    /// Ceasul este împerecheat și are jocul instalat.
    var ready: Bool { get }
    /// Cere ceasului o copie a fermei.
    func request()
    /// Trimite ceasului o fermă; el întreabă înainte să o înlocuiască pe a lui.
    func send(save: Data)
    var onSave: ((Data) -> Void)? { get set }
    var onChange: (() -> Void)? { get set }
}

/// Copiile fermei păstrate pe telefon: ultimele trei, cea mai nouă prima.
struct Shelf {
    let folder: URL
    init() { folder = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("Ferma/Copii", isDirectory: true); try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true) }
    var files: [URL] { ((try? FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)) ?? []).filter { $0.pathExtension == "fermasave" }.sorted { $0.lastPathComponent > $1.lastPathComponent } }
    func add(_ d: Data) { if let last = files.first, (try? Data(contentsOf: last)) == d { return }; let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.dateFormat = "yyyy-MM-dd HH.mm.ss"; try? d.write(to: folder.appendingPathComponent("Ferma \(f.string(from: Date())).fermasave"), options: .atomic); for u in files.dropFirst(3) { try? FileManager.default.removeItem(at: u) } }
}

/// Ecranul de pe iPhone: starea ceasului, copia fermei, export și import.
public struct FermaPhoneView: View {
    private let link: (any FermaWatchLink)?, shelf = Shelf()
    @State private var copies: [URL] = []; @State private var ready = false; @State private var pick = false; @State private var note: String?; @State private var waiting = false
    public init(link: (any FermaWatchLink)? = nil) { self.link = link }
    public var body: some View {
        NavigationStack {
            List {
                Section { Label(ready ? "Ceasul are jocul instalat" : "Nu găsesc jocul pe ceas", systemImage: ready ? "checkmark.circle.fill" : "applewatch.slash").foregroundStyle(ready ? .green : .secondary); if !ready { Text("Deschide aplicația Watch de pe iPhone și instalează „Ferma” din lista de jos. Jocul se joacă doar pe ceas.").font(.footnote) } }
                Section("Copia fermei") {
                    Button { waiting = true; link?.request(); Task { try? await Task.sleep(for: .seconds(20)); if waiting { waiting = false; note = "Ceasul nu a răspuns. Deschide jocul pe ceas și încearcă din nou." } } } label: { HStack { Text("Ia o copie de pe ceas"); if waiting { Spacer(); ProgressView() } } }.disabled(!ready || waiting)
                    ForEach(copies, id: \.self) { u in let f = (try? Data(contentsOf: u)).flatMap { try? SaveStore.decode($0) }; HStack { VStack(alignment: .leading) { Text(u.deletingPathExtension().lastPathComponent); if let f { Text("Nivelul \(f.level) · \(f.coins) monede").font(.footnote).foregroundStyle(.secondary) } }; Spacer(); ShareLink(item: u) { Image(systemName: "square.and.arrow.up") }.buttonStyle(.borderless).accessibilityLabel("Trimite sau salvează copia") } }
                }
                Section { Button("Pune o fermă pe ceas…") { pick = true }.disabled(!ready) } footer: { Text("Alege un fișier .fermasave. Ceasul te întreabă înainte să înlocuiască ferma de pe el.") }
            }.navigationTitle("Ferma de Buzunar")
        }
        .onAppear { refresh(); link?.onChange = { refresh() }; link?.onSave = { d in guard (try? SaveStore.decode(d)) != nil else { note = "Copia primită este stricată."; return }; shelf.add(d); if waiting { waiting = false; note = "Copia a fost salvată." }; refresh() } }
        .onDisappear { link?.onChange = nil; link?.onSave = nil }
        .fileImporter(isPresented: $pick, allowedContentTypes: [UTType(exportedAs: "ro.fermadebuzunar.salvare"), .data]) { r in
            guard case .success(let u) = r else { return }; let open = u.startAccessingSecurityScopedResource(); defer { if open { u.stopAccessingSecurityScopedResource() } }
            guard let d = try? Data(contentsOf: u), let f = try? SaveStore.decode(d) else { note = "Fișierul nu este o fermă bună."; return }; link?.send(save: d); note = "Am trimis ferma de nivel \(f.level). Deschide jocul pe ceas și confirmă."
        }
        .alert(note ?? "", isPresented: Binding(get: { note != nil }, set: { if !$0 { note = nil } })) { Button("Bine", role: .cancel) {} }
    }
    private func refresh() { ready = link?.ready ?? false; copies = shelf.files }
}
