import SwiftUI

struct PriceView: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        ScrollView {
            ViewThatFits(in: .horizontal) {
                HStack(alignment: .top, spacing: 20) {
                    picks
                        .frame(maxWidth: 640)
                    EstimateCard()
                        .frame(width: 320)
                }
                .frame(minWidth: 760)
                VStack(alignment: .leading, spacing: 20) {
                    EstimateCard()
                    picks
                }
            }
            .padding(20)
            .frame(maxWidth: 1040, alignment: .leading)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .navigationTitle("Price")
        #if os(iOS)
        .navigationBarTitleDisplayMode(.inline)
        #endif
        .benchScreen()
    }

    private var picks: some View {
        VStack(alignment: .leading, spacing: 16) {
            Kicker(text: "Customizer")
            Text("Price a machine.")
                .font(Typeface.serif(32, relativeTo: .largeTitle))
            Text("Pick the parts. The total is an estimate, not final, and it can vary.")
                .font(Typeface.sans(15, relativeTo: .subheadline))
                .foregroundStyle(BenchColor.mist)
                .fixedSize(horizontal: false, vertical: true)

            LazyVGrid(columns: [GridItem(.adaptive(minimum: 148), spacing: 8)], alignment: .leading, spacing: 8) {
                ForEach(Catalog.presets) { preset in
                    let active = model.matchingPresetID == preset.id
                    Button {
                        model.apply(preset)
                    } label: {
                        Text(preset.name)
                            .font(Typeface.sansMedium(13, relativeTo: .caption))
                            .foregroundStyle(active ? BenchColor.ink : BenchColor.paper)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 8)
                            .padding(.horizontal, 8)
                            .background(active ? BenchColor.led : BenchColor.panel, in: Capsule())
                    }
                    .buttonStyle(.plain)
                }
            }

            VStack(spacing: 10) {
                ForEach(PartSlot.allCases) { slot in
                    HStack(alignment: .center, spacing: 12) {
                        Text(slot.title)
                            .font(Typeface.sansMedium(14, relativeTo: .subheadline))
                            .frame(width: 84, alignment: .leading)
                        Picker(slot.title, selection: model.binding(for: slot)) {
                            ForEach(Catalog.options(for: slot)) { option in
                                Text("\(option.name) · \(Money.string(option.price))")
                                    .tag(option.id)
                            }
                        }
                        .pickerStyle(.menu)
                        .tint(BenchColor.paper)
                        .frame(maxWidth: .infinity, alignment: .leading)
                    }
                    .padding(.horizontal, 12)
                    .padding(.vertical, 8)
                    .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
                }
            }
        }
    }

}

private struct EstimateCard: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        @Bindable var model = model
        let total = model.estimate
        let budget = Int(model.budget.rounded())
        let over = total > budget
        let gap = abs(total - budget)
        let ratio = budget == 0 ? 1.0 : min(Double(total) / Double(budget), 1.0)

        VStack(alignment: .leading, spacing: 12) {
            Kicker(text: "Estimated price")
            Text(Money.string(total))
                .font(Typeface.serif(48, relativeTo: .largeTitle))
            Text(Policy.estimate)
                .font(Typeface.sans(13, relativeTo: .caption))
                .foregroundStyle(BenchColor.mist)

            VStack(alignment: .leading, spacing: 6) {
                HStack {
                    Text("Budget")
                        .font(Typeface.sansMedium(14))
                    Spacer()
                    Text(Money.string(model.budget))
                        .font(Typeface.serif(18, relativeTo: .headline))
                }
                Slider(value: $model.budget, in: 500...12000, step: 50)
                    .tint(BenchColor.led)
                    .accessibilityLabel("Budget")
                GeometryReader { geo in
                    ZStack(alignment: .leading) {
                        Capsule().fill(BenchColor.ink)
                        Capsule()
                            .fill(over ? BenchColor.ember : BenchColor.led)
                            .frame(width: max(8, geo.size.width * ratio))
                    }
                }
                .frame(height: 8)
                .accessibilityElement()
                .accessibilityLabel("Estimate against budget")
                .accessibilityValue(over ? "Over by \(Money.string(gap))" : "Under by \(Money.string(gap))")
                Text(over
                    ? "\(Money.string(total)) of \(Money.string(budget)). Over by \(Money.string(gap))."
                    : "\(Money.string(total)) of \(Money.string(budget)). Under by \(Money.string(gap)).")
                    .font(Typeface.sans(13, relativeTo: .caption))
                    .foregroundStyle(BenchColor.mist)
                    .fixedSize(horizontal: false, vertical: true)
            }

            PolicyCard(text: Policy.assembly)
            PolicyCard(text: Policy.shipping)
            PolicyCard(text: Policy.fault)
        }
        .padding(16)
        .background(BenchColor.ink2, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        .overlay {
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .stroke(BenchColor.line, lineWidth: 1)
        }
    }
}
