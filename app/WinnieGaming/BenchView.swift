import SwiftUI

struct BenchView: View {
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 22) {
                Kicker(text: "The bench")
                Text("Four steps, then it is yours.")
                    .font(Typeface.serif(34, relativeTo: .largeTitle))
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 220), spacing: 12)], spacing: 12) {
                    ForEach(Catalog.steps) { step in
                        VStack(alignment: .leading, spacing: 8) {
                            Text(step.id)
                                .font(Typeface.serif(28, relativeTo: .title))
                                .foregroundStyle(BenchColor.brass)
                            Text(step.title)
                                .font(Typeface.sansSemi(18))
                            Text(step.body)
                                .font(Typeface.sans(15, relativeTo: .subheadline))
                                .foregroundStyle(BenchColor.mist)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        .padding(16)
                        .frame(maxWidth: .infinity, minHeight: 160, alignment: .topLeading)
                        .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    }
                }

                Kicker(text: "The short list")
                Text("Parts I will buy again.")
                    .font(Typeface.serif(32, relativeTo: .largeTitle))
                Text("I do not keep a warehouse. I keep cases, coolers, and power supplies that have already survived more than one build.")
                    .font(Typeface.sans(15, relativeTo: .subheadline))
                    .foregroundStyle(BenchColor.mist)
                    .fixedSize(horizontal: false, vertical: true)

                LazyVGrid(columns: [GridItem(.adaptive(minimum: 240), spacing: 12)], spacing: 12) {
                    ForEach(Catalog.ledger) { item in
                        VStack(alignment: .leading, spacing: 6) {
                            Text(item.title)
                                .font(Typeface.sansSemi(17))
                            Text(item.body)
                                .font(Typeface.sans(15))
                                .fixedSize(horizontal: false, vertical: true)
                            Text(item.note)
                                .font(Typeface.serifItalic(16, relativeTo: .subheadline))
                                .foregroundStyle(BenchColor.brass)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        .padding(16)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    }
                }
            }
            .padding(20)
            .frame(maxWidth: 960, alignment: .leading)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .textSelection(.enabled)
        .navigationTitle("Bench")
        #if os(iOS)
        .navigationBarTitleDisplayMode(.inline)
        #endif
        .benchScreen()
    }
}
