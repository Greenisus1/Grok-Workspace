import SwiftUI

enum AppSection: String, CaseIterable, Identifiable {
    case builds
    case price
    case bench
    case contact

    var id: String { rawValue }

    var title: String {
        switch self {
        case .builds: "Builds"
        case .price: "Price"
        case .bench: "Bench"
        case .contact: "Contact"
        }
    }

    var symbol: String {
        switch self {
        case .builds: "desktopcomputer"
        case .price: "slider.horizontal.3"
        case .bench: "wrench.and.screwdriver"
        case .contact: "bubble.left.and.bubble.right"
        }
    }
}

@MainActor
@Observable
final class AppModel {
    var section: AppSection = .builds
    var highlightedBuildID: String? = Catalog.builds.first?.id
    var budget: Double = 2000
    var picks: [PartSlot: String]
    var quoteBuildName: String?

    init() {
        Typeface.register()
        picks = Catalog.presets.first { $0.id == "daily" }?.picks ?? [:]
    }

    var highlightedBuild: BenchBuild? {
        Catalog.builds.first { $0.id == highlightedBuildID }
    }

    var estimate: Int {
        PartSlot.allCases.reduce(0) { sum, slot in
            let selected = picks[slot]
            let price = Catalog.options(for: slot).first { $0.id == selected }?.price ?? 0
            return sum + price
        }
    }

    var matchingPresetID: String? {
        Catalog.presets.first { $0.picks == picks }?.id
    }

    func binding(for slot: PartSlot) -> Binding<String> {
        Binding(
            get: { self.picks[slot] ?? "" },
            set: { self.picks[slot] = $0 }
        )
    }

    func apply(_ preset: Preset) {
        picks = preset.picks
    }

    func requestQuote(for build: BenchBuild) {
        quoteBuildName = build.name
        section = .contact
    }

    var quoteNote: String {
        let machine = quoteBuildName.map { "I want a quote for \($0)." } ?? "I want a quote for a machine."
        return """
        \(machine)

        $30 puts it together in Woodbury, Cottage Grove, Minneapolis, or within 30 miles. I can also bring old working PC parts, or a working laptop.

        I will pay for the parts and the shipping before anything is bought or shipped. The shipping company has to insure the package.
        """
    }
}
