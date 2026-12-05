import SwiftUI

struct BuildDetail: View {
    @Environment(AppModel.self) private var model
    let build: BenchBuild
    var showsOwnTitle = true

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                ViewThatFits(in: .horizontal) {
                    HStack(alignment: .top, spacing: 16) {
                        intro
                        TowerMark()
                    }
                    .frame(minWidth: 460)
                    intro
                }

                priceBlock
                BenchButton(title: "Get this quote") {
                    model.requestQuote(for: build)
                }
                PolicyCard(text: build.priceNote)
                PolicyCard(text: Policy.shipping)
                PolicyCard(text: Policy.fault)

                VStack(alignment: .leading, spacing: 10) {
                    Kicker(text: "Parts")
                    ForEach(build.specs) { spec in
                        HStack(alignment: .firstTextBaseline, spacing: 12) {
                            Text(spec.label)
                                .font(Typeface.sansMedium(14, relativeTo: .subheadline))
                                .foregroundStyle(BenchColor.brass)
                                .frame(width: 92, alignment: .leading)
                            Text(spec.value)
                                .font(Typeface.sans(15, relativeTo: .body))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        .padding(.vertical, 6)
                        .overlay(alignment: .bottom) {
                            Rectangle().fill(BenchColor.line).frame(height: 1)
                        }
                    }
                }

                if !build.includes.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        Kicker(text: "Included")
                        ForEach(build.includes, id: \.self) { item in
                            HStack(alignment: .firstTextBaseline, spacing: 8) {
                                Image(systemName: "checkmark")
                                    .font(.system(size: 12, weight: .semibold))
                                    .foregroundStyle(BenchColor.led)
                                Text(item)
                                    .font(Typeface.sans(15))
                            }
                        }
                    }
                }

                Text(build.story)
                    .font(Typeface.sans(15, relativeTo: .body))
                    .foregroundStyle(BenchColor.mist)
                    .fixedSize(horizontal: false, vertical: true)

                PolicyCard(text: Policy.assembly)
            }
            .padding(20)
            .frame(maxWidth: 720, alignment: .leading)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .textSelection(.enabled)
        .navigationTitle(showsOwnTitle ? build.name : "")
        #if os(iOS)
        .navigationBarTitleDisplayMode(.inline)
        #endif
        .benchScreen()
    }

    private var intro: some View {
        VStack(alignment: .leading, spacing: 8) {
            Kicker(text: build.role)
            Text(build.name)
                .font(Typeface.serif(40, relativeTo: .largeTitle))
            Text(build.point)
                .font(Typeface.sans(16))
                .foregroundStyle(BenchColor.mist)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private var priceBlock: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 8) {
                Text("Everywhere else")
                    .font(Typeface.sans(13, relativeTo: .caption))
                    .foregroundStyle(BenchColor.mist)
                Text(Money.string(build.elsewhere))
                    .font(Typeface.sans(13, relativeTo: .caption))
                    .foregroundStyle(BenchColor.mist)
                    .strikethrough()
            }
            Text(Money.string(build.estimate))
                .font(Typeface.serif(52, relativeTo: .largeTitle))
            Text(Policy.estimate)
                .font(Typeface.sans(13, relativeTo: .caption))
                .foregroundStyle(BenchColor.mist)
        }
    }
}
