import SwiftUI

struct RootView: View {
    #if !os(watchOS)
    @Environment(\.horizontalSizeClass) private var sizeClass
    #endif
    @EnvironmentObject private var health: HealthStore
    @EnvironmentObject private var coach: CoachService

    var body: some View {
        Group {
            #if os(watchOS)
            TabView {
                DashboardView()
                CoachChatView()
            }
            .tabViewStyle(.verticalPage)
            #else
            if sizeClass == .regular {
                NavigationSplitView {
                    DashboardView()
                } detail: {
                    CoachChatView()
                }
                .navigationSplitViewStyle(.balanced)
            } else {
                TabView {
                    DashboardView()
                        .tabItem { Label("Today", systemImage: "heart.text.square") }
                    CoachChatView()
                        .tabItem { Label("Coach", systemImage: "bubble.left.and.bubble.right") }
                }
            }
            #endif
        }
        .task {
            coach.prepare()
            await health.connectAndLoad()
        }
    }
}

struct DashboardView: View {
    @EnvironmentObject private var health: HealthStore

    var body: some View {
        NavigationStack {
            List {
                if let message = health.statusMessage {
                    Section {
                        Text(message)
                            .foregroundStyle(.secondary)
                    }
                }
                if let today = health.today {
                    Section("Today") {
                        metric("figure.walk", "Steps", today.steps.map { Int($0).formatted() })
                        metric("flame", "Active energy", today.activeCalories.map { "\(Int($0)) kcal" })
                        metric("figure.run", "Exercise", today.exerciseMinutes.map { "\(Int($0)) min" })
                        metric("bed.double", "Sleep", today.sleepHours.map { String(format: "%.1f h", $0) })
                        metric("heart", "Resting heart rate", today.restingHR.map { "\(Int($0)) bpm" })
                        if let kilograms = health.latestWeightKg {
                            metric("scalemass", "Weight", HealthStore.weightText(kg: kilograms))
                        }
                    }
                }
                #if os(watchOS)
                if let average = health.weekStepAverage {
                    Section("This week") {
                        metric("figure.walk", "Daily steps", average.formatted())
                        metric("figure.strengthtraining.traditional", "Workouts", "\(health.workouts.count)")
                    }
                }
                #else
                Section("Last 7 days") {
                    if health.days.contains(where: { $0.steps != nil }) {
                        StepBars(days: health.days)
                            .listRowInsets(EdgeInsets(top: 12, leading: 16, bottom: 12, trailing: 16))
                    }
                    ForEach(health.days.reversed()) { day in
                        HStack {
                            Text(day.date, format: .dateTime.weekday(.abbreviated).month(.abbreviated).day())
                            Spacer()
                            Text(day.steps.map { "\(Int($0).formatted()) steps" } ?? "No steps")
                                .foregroundStyle(.secondary)
                                .monospacedDigit()
                        }
                        .font(.subheadline)
                    }
                }
                if !health.workouts.isEmpty {
                    Section("Workouts") {
                        ForEach(health.workouts) { workout in
                            HStack {
                                Text(workout.name)
                                Spacer()
                                Text("\(workout.minutes) min")
                                    .foregroundStyle(.secondary)
                                Text(workout.end, format: .dateTime.weekday(.abbreviated))
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                }
                #endif
                Section {
                    Text("Coaching only. This is not a diagnosis or a treatment plan.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .navigationTitle("Health Coach")
            #if os(iOS)
            .navigationBarTitleDisplayMode(.large)
            #endif
            .toolbar {
                Button {
                    Task { await health.refresh() }
                } label: {
                    Image(systemName: "arrow.clockwise")
                }
                .accessibilityLabel("Refresh health data")
                .disabled(health.isLoading)
            }
            .refreshable { await health.refresh() }
            .overlay {
                if health.isLoading && health.days.isEmpty {
                    ProgressView("Reading Health")
                }
            }
        }
    }

    @ViewBuilder
    private func metric(_ symbol: String, _ title: String, _ value: String?) -> some View {
        HStack {
            Label(title, systemImage: symbol)
            Spacer()
            Text(value ?? "No data")
                .fontWeight(.semibold)
                .monospacedDigit()
                .foregroundStyle(value == nil ? .secondary : .primary)
        }
    }
}

struct StepBars: View {
    let days: [DaySummary]

    var body: some View {
        let peak = max(days.compactMap(\.steps).max() ?? 1, 1)
        HStack(alignment: .bottom, spacing: 8) {
            ForEach(days) { day in
                VStack(spacing: 6) {
                    Spacer(minLength: 0)
                    RoundedRectangle(cornerRadius: 5, style: .continuous)
                        .fill(Color.accentColor)
                        .frame(height: max(4, CGFloat((day.steps ?? 0) / peak) * 72))
                    Text(day.date, format: .dateTime.weekday(.narrow))
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity)
            }
        }
        .frame(height: 104)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Steps for the last 7 days")
    }
}
