import SwiftUI

struct RootView: View {
    @Environment(AppModel.self) private var model
    #if os(iOS)
    @Environment(\.horizontalSizeClass) private var sizeClass
    #endif

    var body: some View {
        Group {
            #if os(iOS)
            if sizeClass == .compact {
                PhoneRoot()
            } else {
                DuoRoot()
            }
            #else
            DuoRoot()
            #endif
        }
        .font(Typeface.sans(17))
        .preferredColorScheme(.dark)
        #if os(macOS)
        .frame(minWidth: 960, minHeight: 640)
        #endif
    }
}

struct PhoneRoot: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        @Bindable var model = model
        TabView(selection: $model.section) {
            BuildsPhone()
                .tabItem { Label("Builds", systemImage: AppSection.builds.symbol) }
                .tag(AppSection.builds)
            NavigationStack {
                PriceView()
            }
            .tabItem { Label("Price", systemImage: AppSection.price.symbol) }
            .tag(AppSection.price)
            NavigationStack {
                BenchView()
            }
            .tabItem { Label("Bench", systemImage: AppSection.bench.symbol) }
            .tag(AppSection.bench)
            NavigationStack {
                ContactView()
            }
            .tabItem { Label("Contact", systemImage: AppSection.contact.symbol) }
            .tag(AppSection.contact)
        }
        #if os(iOS)
        .toolbarBackground(.visible, for: .tabBar)
        .toolbarBackground(BenchColor.ink, for: .tabBar)
        .toolbarColorScheme(.dark, for: .tabBar)
        #endif
    }
}

struct DuoRoot: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        @Bindable var model = model
        NavigationSplitView {
            List(selection: $model.section) {
                Section {
                    VStack(alignment: .leading, spacing: 8) {
                        Wordmark(size: 26)
                        BenchOpenBadge()
                    }
                    .padding(.vertical, 8)
                    .listRowBackground(Color.clear)
                    .listRowSeparator(.hidden)
                }
                Section {
                    ForEach(AppSection.allCases) { section in
                        Label(section.title, systemImage: section.symbol)
                            .tag(section)
                    }
                }
            }
            .listStyle(.sidebar)
            .scrollContentBackground(.hidden)
            .navigationTitle("WinnieGaming")
            .background(BenchColor.ink)
        } detail: {
            NavigationStack {
                switch model.section {
                case .builds:
                    BuildsDuo()
                case .price:
                    PriceView()
                case .bench:
                    BenchView()
                case .contact:
                    ContactView()
                }
            }
            .background(BenchColor.ink)
        }
        .navigationSplitViewStyle(.balanced)
        .background(BenchColor.ink)
    }
}

@main
struct WinnieGamingApp: App {
    @State private var model = AppModel()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(model)
        }
        #if os(visionOS)
        .defaultSize(width: 1280, height: 840)
        .windowStyle(.plain)
        #endif
    }
}

#Preview("iPhone") {
    RootView()
        .environment(AppModel())
}

#Preview("Build") {
    NavigationStack {
        BuildDetail(build: Catalog.builds[0])
    }
    .environment(AppModel())
}
