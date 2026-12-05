import CoreText
import SwiftUI

enum BenchColor {
    static let ink = Color(red: 18 / 255, green: 20 / 255, blue: 16 / 255)
    static let ink2 = Color(red: 24 / 255, green: 27 / 255, blue: 22 / 255)
    static let panel = Color(red: 28 / 255, green: 32 / 255, blue: 27 / 255)
    static let paper = Color(red: 239 / 255, green: 232 / 255, blue: 216 / 255)
    static let brass = Color(red: 198 / 255, green: 161 / 255, blue: 90 / 255)
    static let led = Color(red: 214 / 255, green: 255 / 255, blue: 74 / 255)
    static let mist = Color(red: 201 / 255, green: 195 / 255, blue: 182 / 255)
    static let line = Color(red: 239 / 255, green: 232 / 255, blue: 216 / 255).opacity(0.16)
    static let ember = Color(red: 226 / 255, green: 91 / 255, blue: 42 / 255)
}

enum Typeface {
    private static let files = [
        "InstrumentSerif-Regular",
        "InstrumentSerif-Italic",
        "Outfit-Regular",
        "Outfit-Medium",
        "Outfit-SemiBold",
    ]

    static func register() {
        for name in files {
            let url = Bundle.main.url(forResource: name, withExtension: "ttf")
                ?? Bundle.main.url(forResource: name, withExtension: "ttf", subdirectory: "Fonts")
            guard let url else { continue }
            CTFontManagerRegisterFontsForURL(url as CFURL, .process, nil)
        }
    }

    static func serif(_ size: CGFloat, relativeTo style: Font.TextStyle = .title) -> Font {
        .custom("InstrumentSerif-Regular", size: size, relativeTo: style)
    }

    static func serifItalic(_ size: CGFloat, relativeTo style: Font.TextStyle = .title) -> Font {
        .custom("InstrumentSerif-Italic", size: size, relativeTo: style)
    }

    static func sans(_ size: CGFloat, relativeTo style: Font.TextStyle = .body) -> Font {
        .custom("Outfit-Regular", size: size, relativeTo: style)
    }

    static func sansMedium(_ size: CGFloat, relativeTo style: Font.TextStyle = .body) -> Font {
        .custom("Outfit-Medium", size: size, relativeTo: style)
    }

    static func sansSemi(_ size: CGFloat, relativeTo style: Font.TextStyle = .headline) -> Font {
        .custom("Outfit-SemiBold", size: size, relativeTo: style)
    }
}

enum Money {
    private static let formatter: NumberFormatter = {
        let formatter = NumberFormatter()
        formatter.numberStyle = .currency
        formatter.currencyCode = "USD"
        formatter.maximumFractionDigits = 0
        return formatter
    }()

    static func string(_ value: Int) -> String {
        formatter.string(from: NSNumber(value: value)) ?? "$\(value)"
    }

    static func string(_ value: Double) -> String {
        string(Int(value.rounded()))
    }
}

struct Wordmark: View {
    var size: CGFloat = 28

    var body: some View {
        HStack(spacing: 0) {
            Text("Winnie")
            Text("Gaming")
                .foregroundStyle(BenchColor.brass)
        }
        .font(Typeface.serif(size, relativeTo: .title))
        .foregroundStyle(BenchColor.paper)
        .accessibilityLabel("WinnieGaming")
    }
}

struct BenchOpenBadge: View {
    var body: some View {
        HStack(spacing: 6) {
            Circle()
                .fill(BenchColor.led)
                .frame(width: 8, height: 8)
                .accessibilityHidden(true)
            Text("Bench open")
                .font(Typeface.sansMedium(13, relativeTo: .caption))
        }
        .foregroundStyle(BenchColor.paper)
        .accessibilityElement(children: .combine)
    }
}

struct Kicker: View {
    let text: String

    var body: some View {
        Text(text.uppercased())
            .font(.system(size: 11, weight: .medium, design: .monospaced))
            .foregroundStyle(BenchColor.brass)
            .tracking(0.6)
    }
}
