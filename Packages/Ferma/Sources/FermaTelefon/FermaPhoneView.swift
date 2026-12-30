import FarmCore
import SwiftUI
/// Ecranul de pe iPhone al jocului.
public struct FermaPhoneView: View {
    public init() {}
    public var body: some View { VStack(spacing: 12) { Text("Ferma de Buzunar").font(.title.bold()); Text("Deschide jocul pe ceas.") }.padding() }
}
