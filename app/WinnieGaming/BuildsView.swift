import SwiftUI

struct BuildRow: View {
    let build: BenchBuild

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(build.role.uppercased())
                .font(.system(size: 11, weight: .medium, design: .monospaced))
                .foregroundStyle(BenchColor.brass)
            HStack(alignment: .firstTextBaseline, spacing: 12) {
                Text(build.name)
                    .font(Typeface.serif(22, relativeTo: .title2))
                    .foregroundStyle(BenchColor.paper)
                Spacer(minLength: 8)
                Text(Money.string(build.estimate))
                    .font(Typeface.serif(20, relativeTo: .title3))
                    .foregroundStyle(BenchColor.paper)
            }
            Text(build.point)
                .font(Typeface.sans(14, relativeTo: .subheadline))
                .foregroundStyle(BenchColor.mist)
                .lineLimit(3)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(.vertical, 6)
        .accessibilityElement(children: .combine)
    }
}

struct BuildsHeader: View {
    var showsBrand = true

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if showsBrand {
                Wordmark(size: 26)
                BenchOpenBadge()
            }
            Kicker(text: "On the bench")
            Text("Six machines this month.")
                .font(Typeface.serif(32, relativeTo: .largeTitle))
                .foregroundStyle(BenchColor.paper)
            Text("Examples only. $30 and I put it together, only in Woodbury, Cottage Grove, Minneapolis, or within 30 miles. Part prices are not final and can vary.")
                .font(Typeface.sans(15, relativeTo: .subheadline))
                .foregroundStyle(BenchColor.mist)
                .fixedSize(horizontal: false, vertical: true)
            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                ForEach(Catalog.ruler, id: \.0) { item in
                    VStack(alignment: .leading, spacing: 2) {
                        Text(item.0.uppercased())
                            .font(.system(size: 10, weight: .medium, design: .monospaced))
                            .foregroundStyle(BenchColor.brass)
                        Text(item.1)
                            .font(Typeface.serif(18, relativeTo: .headline))
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }
            }
        }
        .padding(.vertical, 8)
        .textSelection(.enabled)
    }
}

struct BuildsPhone: View {
    var body: some View {
        NavigationStack {
            List {
                Section {
                    BuildsHeader()
                        .listRowBackground(BenchColor.ink)
                        .listRowSeparator(.hidden)
                }
                Section {
                    ForEach(Catalog.builds) { build in
                        NavigationLink(value: build.id) {
                            BuildRow(build: build)
                        }
                        .listRowBackground(BenchColor.panel)
                    }
                }
            }
            .listStyle(.plain)
            .scrollContentBackground(.hidden)
            .navigationTitle("Builds")
            #if os(iOS)
            .navigationBarTitleDisplayMode(.inline)
            #endif
            .navigationDestination(for: String.self) { id in
                if let build = Catalog.build(id) {
                    BuildDetail(build: build)
                }
            }
            .benchScreen()
        }
    }
}

struct BuildsDuo: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        @Bindable var model = model
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 0) {
                buildList(selection: $model.highlightedBuildID)
                    .frame(minWidth: 280, idealWidth: 340, maxWidth: 400)
                Rectangle()
                    .fill(BenchColor.line)
                    .frame(width: 1)
                detail
            }
            .frame(minWidth: 720)
            detail
        }
        .benchScreen()
    }

    private func buildList(selection: Binding<String?>) -> some View {
        List(selection: selection) {
            Section {
                BuildsHeader(showsBrand: false)
                    .listRowBackground(BenchColor.ink2)
                    .listRowSeparator(.hidden)
            }
            Section {
                ForEach(Catalog.builds) { build in
                    BuildRow(build: build)
                        .tag(Optional(build.id))
                        .listRowBackground(BenchColor.panel)
                }
            }
        }
        .listStyle(.plain)
        .scrollContentBackground(.hidden)
        .background(BenchColor.ink2)
    }

    @ViewBuilder
    private var detail: some View {
        if let build = model.highlightedBuild {
            BuildDetail(build: build, showsOwnTitle: false)
        } else {
            ContentUnavailableView(
                "Pick a machine",
                systemImage: "desktopcomputer",
                description: Text("Six machines this month.")
            )
            .benchScreen()
        }
    }
}
