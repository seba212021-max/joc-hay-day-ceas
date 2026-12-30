import FarmCore
import SwiftUI

private struct IconsKey: EnvironmentKey { static let defaultValue: Icons? = nil }
extension EnvironmentValues { var icons: Icons? { get { self[IconsKey.self] } set { self[IconsKey.self] = newValue } } }

/// Text alb gros, cu contur închis, citeț peste orice fundal.
struct Ink: View {
    let text: String, size: CGFloat, color: Color
    init(_ t: String, _ s: CGFloat, _ c: Color = .white) { text = t; size = s; color = c }
    var body: some View {
        let t = Text(text).font(.system(size: size, weight: .black, design: .rounded)).monospacedDigit()
        ZStack { ForEach(0..<8, id: \.self) { k in t.foregroundStyle(Paint.ink).offset(x: 1.3 * cos(Double(k) * .pi / 4), y: 1.3 * sin(Double(k) * .pi / 4)) }; t.foregroundStyle(color) }.accessibilityElement(children: .ignore).accessibilityLabel(text)
    }
}
enum Paint {
    static let ink = Color(red: 0.31, green: 0.17, blue: 0.07), cream = Color(red: 1, green: 0.95, blue: 0.81), sand = Color(red: 0.98, green: 0.87, blue: 0.63), gold = Color(red: 1, green: 0.79, blue: 0.23), wood = Color(red: 0.76, green: 0.48, blue: 0.23), bark = Color(red: 0.56, green: 0.32, blue: 0.14)
    static let leaf = Color(red: 0.42, green: 0.74, blue: 0.22), berry = Color(red: 0.91, green: 0.33, blue: 0.24), sky = Color(red: 0.29, green: 0.63, blue: 0.88), ash = Color(red: 0.70, green: 0.66, blue: 0.60)
}
/// Text obișnuit, maro pe hârtie.
struct Note: View {
    let text: String, size: CGFloat, color: Color
    init(_ t: String, _ s: CGFloat = 13, _ c: Color = Paint.ink) { text = t; size = s; color = c }
    var body: some View { Text(text).font(.system(size: size, weight: .bold, design: .rounded)).foregroundStyle(color).fixedSize(horizontal: false, vertical: true) }
}
/// Desenul unui produs, om sau semn din atlas.
struct Pic: View {
    let id: String, side: CGFloat; @Environment(\.icons) private var icons
    init(_ id: String, _ side: CGFloat) { self.id = id; self.side = side }
    var body: some View { Group { if let i = icons?[id] { Image(uiImage: i).resizable().scaledToFit() } else { Color.clear } }.frame(width: side, height: side).accessibilityHidden(true) }
}
/// Apăsarea turtește puțin butonul.
struct Squash: ButtonStyle { func makeBody(configuration c: Configuration) -> some View { c.label.scaleEffect(c.isPressed ? 0.88 : 1).animation(.spring(duration: 0.18), value: c.isPressed) } }
enum Tone: String { case galben, verde, albastru, rosu, crem, gri
    var color: Color { switch self { case .galben: return Paint.gold; case .verde: return Paint.leaf; case .albastru: return Paint.sky; case .rosu: return Paint.berry; case .crem: return Paint.sand; case .gri: return Paint.ash } } }
/// Buton rotund pictat. Ținta are cel puțin 40 de puncte.
struct Knob: View {
    let icon: String, name: String, tone: Tone, side: CGFloat, badge: String?, faded: Bool, action: () -> Void
    init(_ icon: String, _ name: String, _ tone: Tone = .crem, side: CGFloat = 44, badge: String? = nil, faded: Bool = false, action: @escaping () -> Void) { self.icon = icon; self.name = name; self.tone = tone; self.side = side; self.badge = badge; self.faded = faded; self.action = action }
    var body: some View {
        Button(action: action) {
            ZStack { Pic("b_" + tone.rawValue, side); Pic(icon, side * 0.68).opacity(faded ? 0.45 : 1) }
                .overlay(alignment: .bottomTrailing) { if let badge { Ink(badge, 12).offset(x: 3, y: 3) } }.frame(width: max(40, side), height: max(40, side)).contentShape(Circle())
        }.buttonStyle(Squash()).accessibilityLabel(name)
    }
}
/// Buton lat pictat, cu text și, opțional, un preț cu semnul lui.
struct Plank: View {
    let text: String, icon: String?, amount: String?, tone: Tone, action: () -> Void
    init(_ text: String, icon: String? = nil, amount: String? = nil, _ tone: Tone = .verde, action: @escaping () -> Void) { self.text = text; self.icon = icon; self.amount = amount; self.tone = tone; self.action = action }
    var body: some View {
        Button(action: action) {
            HStack(spacing: 4) { if !text.isEmpty { Ink(text, 14).lineLimit(1).minimumScaleFactor(0.7) }; if let icon { Pic(icon, 20) }; if let amount { Ink(amount, 14).lineLimit(1).fixedSize() } }
                .padding(.horizontal, 10).frame(minWidth: 52, minHeight: 36)
                .background(RoundedRectangle(cornerRadius: 13).fill(tone.color)).overlay(RoundedRectangle(cornerRadius: 13).fill(LinearGradient(colors: [.white.opacity(0.45), .clear, .black.opacity(0.14)], startPoint: .top, endPoint: .bottom)))
                .overlay(RoundedRectangle(cornerRadius: 13).strokeBorder(Paint.cream, lineWidth: 2).padding(1.5)).overlay(RoundedRectangle(cornerRadius: 13).strokeBorder(Paint.ink, lineWidth: 1.8)).padding(.vertical, 2).contentShape(Rectangle())
        }.buttonStyle(Squash()).accessibilityLabel([text, amount ?? ""].filter { !$0.isEmpty }.joined(separator: " ")).layoutPriority(text.isEmpty ? 1 : 0)
    }
}
/// Ce lipsește se vede cu roșu.
struct Need: View {
    let id: String, have, want: Int
    var body: some View { HStack(spacing: 1) { Pic(id, 22); Note("\(have)/\(want)", 12, have >= want ? Color(red: 0.25, green: 0.5, blue: 0.1) : Color(red: 0.8, green: 0.16, blue: 0.08)) }.accessibilityElement(children: .ignore).accessibilityLabel("\(Content.shared.name(id)) \(have) din \(want)") }
}
struct Needs: View {
    let farm: Farm, needs: [String: Int]
    var body: some View { HStack(spacing: 5) { ForEach(needs.sorted { $0.key < $1.key }, id: \.key) { Need(id: $0.key, have: farm.count($0.key), want: $0.value) } } }
}
/// Bara de progres, cu timpul rămas.
struct Bar: View {
    let part: Double, text: String
    var body: some View {
        GeometryReader { g in ZStack(alignment: .leading) { Capsule().fill(Paint.bark.opacity(0.35)); Capsule().fill(LinearGradient(colors: [Color(red: 0.68, green: 0.9, blue: 0.3), Paint.leaf], startPoint: .top, endPoint: .bottom)).frame(width: max(14, g.size.width * min(1, max(0, part)))); Ink(text, 12).frame(maxWidth: .infinity) }.overlay(Capsule().strokeBorder(Paint.ink, lineWidth: 1.5)) }.frame(height: 18).accessibilityElement(children: .ignore).accessibilityLabel(text)
    }
}
/// O foaie de hârtie pe scândură: rândul de bază al meniurilor.
struct Card<C: View>: View {
    @ViewBuilder let content: C
    var body: some View { content.padding(7).frame(maxWidth: .infinity).background(RoundedRectangle(cornerRadius: 12).fill(LinearGradient(colors: [.white, Paint.cream], startPoint: .top, endPoint: .bottom))).overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(Paint.wood.opacity(0.8), lineWidth: 1.6)) }
}
/// Rând de ofertă: numele pe toată lățimea, ca să nu se rupă un cuvânt lung, iar dedesubt detaliul și butonul.
struct OfferRow<B: View>: View {
    let pic: String, name: String, note: String, faded: Bool; @ViewBuilder let button: B
    init(_ pic: String, _ name: String, _ note: String, faded: Bool = false, @ViewBuilder button: () -> B) { self.pic = pic; self.name = name; self.note = note; self.faded = faded; self.button = button() }
    var body: some View {
        Card { HStack(spacing: 6) { Pic(pic, 42).opacity(faded ? 0.45 : 1); VStack(alignment: .leading, spacing: 0) { Note(name, 13).lineLimit(1).minimumScaleFactor(0.65); HStack(spacing: 3) { if !note.isEmpty { Note(note, 10.5, Paint.bark).lineLimit(2).minimumScaleFactor(0.8) }; Spacer(minLength: 0); button }.frame(minHeight: 40) } } }
    }
}
/// Titlul stă lângă ceasul sistemului; acolo atingerile nu ajung la joc, deci nu se pune niciun buton.
struct Headline: View {
    let text: String; init(_ t: String) { text = t }
    var body: some View { HStack { Ink(text, 16).lineLimit(1).minimumScaleFactor(0.6); Spacer(minLength: 60) }.frame(height: 34).padding(.leading, 20).padding(.top, 9) }
}
/// Butonul de închidere, mereu în stânga jos. Desenul este mic, ca să nu acopere rândurile; ținta are 50 de puncte.
struct Shut: View {
    let action: () -> Void
    var body: some View { Button(action: action) { ZStack { Pic("b_rosu", 36); Pic("ui_x", 24) }.frame(width: 50, height: 50).contentShape(Rectangle()) }.buttonStyle(Squash()).accessibilityLabel("Închide").padding(.leading, 5).padding(.bottom, 2) }
}
/// Meniu pe tot ecranul: scânduri, titlu, buton de închidere. Coroana derulează. Conținutul primește ora curentă, reîmprospătată în fiecare secundă.
struct Board<C: View>: View {
    let title: String, close: () -> Void; @ViewBuilder let content: (Double) -> C
    var body: some View {
        VStack(spacing: 0) {
            Headline(title)
            TimelineView(.periodic(from: .now, by: 1)) { t in ScrollView { VStack(spacing: 6) { content(t.date.timeIntervalSince1970) }.padding(.horizontal, 10).padding(.top, 3).padding(.bottom, 58) }.scrollIndicators(.hidden) }
        }.background(Timber()).overlay(alignment: .bottom) { LinearGradient(colors: [.clear, Paint.bark.opacity(0.85)], startPoint: .top, endPoint: .bottom).frame(height: 40).ignoresSafeArea().allowsHitTesting(false) }.overlay(alignment: .bottomLeading) { Shut(action: close) }.accessibilityIdentifier("meniu")
    }
}
struct Timber: View {
    var body: some View {
        Canvas { c, s in
            let n = 6, h = s.height / CGFloat(n), tones = [Color(red: 0.80, green: 0.54, blue: 0.29), Color(red: 0.74, green: 0.48, blue: 0.24), Color(red: 0.84, green: 0.58, blue: 0.32)]
            for k in 0..<n {
                let r = CGRect(x: -4, y: CGFloat(k) * h, width: s.width + 8, height: h - 1.5); c.fill(Path(r), with: .linearGradient(Gradient(colors: [tones[k % 3], tones[(k + 1) % 3].opacity(0.92)]), startPoint: CGPoint(x: 0, y: r.minY), endPoint: CGPoint(x: 0, y: r.maxY)))
                for g in 0..<4 { var p = Path(); let y = r.minY + h * (0.2 + 0.2 * CGFloat(g)); p.move(to: CGPoint(x: -4, y: y)); p.addCurve(to: CGPoint(x: s.width + 4, y: y + CGFloat((k * 7 + g * 5) % 5) - 2), control1: CGPoint(x: s.width * 0.3, y: y - 4 + CGFloat((k + g) % 3) * 3), control2: CGPoint(x: s.width * 0.7, y: y + 4 - CGFloat((k * g) % 3) * 3)); c.stroke(p, with: .color(Paint.bark.opacity(0.22)), lineWidth: 1) }
                c.fill(Path(CGRect(x: 0, y: r.maxY, width: s.width, height: 1.5)), with: .color(Paint.ink.opacity(0.65)))
            }
        }.background(Paint.ink).ignoresSafeArea()
    }
}
/// Timp rămas, scurt.
func span(_ s: Double) -> String { let n = max(0, Int(s.rounded(.up))); return n < 60 ? "\(n) s" : n < 3600 ? "\(n / 60) min" + (n < 600 && n % 60 > 0 ? " \(n % 60) s" : "") : n < 86400 ? "\(n / 3600) h" + (n % 3600 >= 60 ? " \(n % 3600 / 60) min" : "") : "\(n / 86400) z \(n % 86400 / 3600) h" }
func short(_ n: Int) -> String { n < 10000 ? "\(n)" : n < 1_000_000 ? String(format: n < 100_000 ? "%.1fk" : "%.0fk", Double(n) / 1000).replacingOccurrences(of: ".", with: ",") : String(format: "%.1fM", Double(n) / 1_000_000).replacingOccurrences(of: ".", with: ",") }
