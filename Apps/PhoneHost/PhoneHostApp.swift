import FermaTelefon
import SwiftUI

@main struct PhoneHostApp: App {
    init() { Bridge.shared.wake() }
    var body: some Scene { WindowGroup { FermaPhoneView(link: Bridge.shared) } }
}
