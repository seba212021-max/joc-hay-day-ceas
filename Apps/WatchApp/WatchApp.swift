import FermaJoc
import SwiftUI

@main struct WatchAppMain: App {
    /// `-scena nume` pornește o fermă demonstrativă; folosit doar de capturile și testele automate.
    private let scene = UserDefaults.standard.volatileDomain(forName: UserDefaults.argumentDomain)["scena"] as? String
    init() { Bridge.shared.wake() }
    var body: some Scene { WindowGroup { FermaRootView(demo: scene, link: Bridge.shared) } }
}
