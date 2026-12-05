import SwiftUI

struct BenchButton: View {
    let title: String
    var prominent = true
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text(title)
                .font(Typeface.sansSemi(16))
                .frame(maxWidth: prominent ? .infinity : nil)
                .padding(.vertical, 12)
                .padding(.horizontal, 16)
                .foregroundStyle(prominent ? BenchColor.ink : BenchColor.paper)
                .background(
                    prominent ? BenchColor.led : BenchColor.panel,
                    in: RoundedRectangle(cornerRadius: 12, style: .continuous)
                )
                .overlay {
                    if !prominent {
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .stroke(BenchColor.line, lineWidth: 1)
                    }
                }
        }
        .buttonStyle(.plain)
    }
}

struct PolicyCard: View {
    let text: String

    var body: some View {
        Text(text)
            .font(Typeface.sans(14, relativeTo: .footnote))
            .foregroundStyle(BenchColor.mist)
            .fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(12)
            .background(BenchColor.panel, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
    }
}

struct TowerMark: View {
    var body: some View {
        ZStack(alignment: .topLeading) {
            RoundedRectangle(cornerRadius: 8, style: .continuous)
                .fill(BenchColor.ink2)
                .overlay {
                    RoundedRectangle(cornerRadius: 8, style: .continuous)
                        .stroke(BenchColor.paper, lineWidth: 1.4)
                }
                .frame(width: 132, height: 196)

            RoundedRectangle(cornerRadius: 2)
                .fill(Color(red: 16 / 255, green: 19 / 255, blue: 15 / 255))
                .frame(width: 16, height: 168)
                .offset(x: 12, y: 14)

            Circle()
                .fill(BenchColor.led)
                .frame(width: 8, height: 8)
                .offset(x: 16, y: 24)

            Circle()
                .stroke(BenchColor.paper.opacity(0.75), lineWidth: 1.2)
                .frame(width: 58, height: 58)
                .offset(x: 46, y: 48)

            Circle()
                .fill(BenchColor.brass)
                .frame(width: 10, height: 10)
                .offset(x: 70, y: 72)

            HStack(spacing: 8) {
                ForEach(0..<3, id: \.self) { _ in
                    ZStack {
                        Circle()
                            .stroke(BenchColor.paper.opacity(0.7), lineWidth: 1)
                        Circle()
                            .fill(BenchColor.brass)
                            .frame(width: 6, height: 6)
                    }
                    .frame(width: 24, height: 24)
                }
            }
            .offset(x: 22, y: 148)

            RoundedRectangle(cornerRadius: 4, style: .continuous)
                .stroke(BenchColor.brass.opacity(0.8), lineWidth: 1.4)
                .frame(width: 48, height: 168)
                .rotationEffect(.degrees(-8))
                .offset(x: 138, y: 18)
        }
        .frame(width: 196, height: 210, alignment: .topLeading)
        .accessibilityLabel("Open mid-tower on the bench")
    }
}

struct ScreenBackground: ViewModifier {
    func body(content: Content) -> some View {
        content
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
            .background(BenchColor.ink)
            .foregroundStyle(BenchColor.paper)
    }
}

extension View {
    func benchScreen() -> some View {
        modifier(ScreenBackground())
    }
}
