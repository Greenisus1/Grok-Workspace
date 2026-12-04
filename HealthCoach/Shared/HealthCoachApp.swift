import SwiftUI

@main
struct HealthCoachApp: App {
    @StateObject private var health = HealthStore()
    @StateObject private var coach = CoachService()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(health)
                .environmentObject(coach)
        }
        #if os(visionOS)
        .defaultSize(width: 1100, height: 760)
        #endif
    }
}
