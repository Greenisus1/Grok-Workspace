import SwiftUI

struct ContactView: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Kicker(text: "Book the bench")
                Text("Want your dream gaming PC?")
                    .font(Typeface.serif(34, relativeTo: .largeTitle))
                    .fixedSize(horizontal: false, vertical: true)
                Text("You can stay in contact on Slack, iMessage, or email.")
                    .font(Typeface.sans(16))
                    .foregroundStyle(BenchColor.mist)

                if let name = model.quoteBuildName {
                    VStack(alignment: .leading, spacing: 4) {
                        Kicker(text: "This quote")
                        Text(name)
                            .font(Typeface.serif(28, relativeTo: .title))
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(16)
                    .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                }

                VStack(spacing: 10) {
                    ContactLink(
                        title: "Slack",
                        subtitle: "WinnieGaming",
                        symbol: "number",
                        url: ContactPoint.slack
                    )
                    ContactLink(
                        title: "iMessage",
                        subtitle: ContactPoint.emailAddress,
                        symbol: "message",
                        url: ContactPoint.message
                    )
                    ContactLink(
                        title: "Email",
                        subtitle: ContactPoint.emailAddress,
                        symbol: "envelope",
                        url: ContactPoint.email
                    )
                    ShareLink(item: model.quoteNote) {
                        contactLabel(title: "Share a note", subtitle: "Send the quote in your own words", symbol: "square.and.arrow.up")
                    }
                    .buttonStyle(.plain)
                }

                Text(model.quoteNote)
                    .font(Typeface.sans(14, relativeTo: .footnote))
                    .foregroundStyle(BenchColor.mist)
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(12)
                    .background(BenchColor.ink2, in: RoundedRectangle(cornerRadius: 12, style: .continuous))

                PolicyCard(text: Policy.assembly)
                PolicyCard(text: Policy.shipping)
                PolicyCard(text: Policy.fault)
            }
            .padding(20)
            .frame(maxWidth: 720, alignment: .leading)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .navigationTitle("Contact")
        #if os(iOS)
        .navigationBarTitleDisplayMode(.inline)
        #endif
        .benchScreen()
    }

    private func contactLabel(title: String, subtitle: String, symbol: String) -> some View {
        HStack(spacing: 12) {
            Image(systemName: symbol)
                .font(.system(size: 16, weight: .semibold))
                .foregroundStyle(BenchColor.led)
                .frame(width: 28)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(Typeface.sansMedium(16))
                    .foregroundStyle(BenchColor.paper)
                Text(subtitle)
                    .font(Typeface.sans(13, relativeTo: .caption))
                    .foregroundStyle(BenchColor.mist)
            }
            Spacer(minLength: 8)
            Image(systemName: "arrow.up.right")
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(BenchColor.brass)
        }
        .padding(14)
        .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
    }
}

private struct ContactLink: View {
    let title: String
    let subtitle: String
    let symbol: String
    let url: URL

    var body: some View {
        Link(destination: url) {
            HStack(spacing: 12) {
                Image(systemName: symbol)
                    .font(.system(size: 16, weight: .semibold))
                    .foregroundStyle(BenchColor.led)
                    .frame(width: 28)
                VStack(alignment: .leading, spacing: 2) {
                    Text(title)
                        .font(Typeface.sansMedium(16))
                        .foregroundStyle(BenchColor.paper)
                    Text(subtitle)
                        .font(Typeface.sans(13, relativeTo: .caption))
                        .foregroundStyle(BenchColor.mist)
                }
                Spacer(minLength: 8)
                Image(systemName: "arrow.up.right")
                    .font(.system(size: 12, weight: .semibold))
                    .foregroundStyle(BenchColor.brass)
            }
            .padding(14)
            .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        }
        .buttonStyle(.plain)
    }
}
