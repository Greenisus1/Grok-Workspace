import Foundation
import HealthKit

struct DaySummary: Identifiable, Hashable {
    let date: Date
    var steps: Double?
    var activeCalories: Double?
    var exerciseMinutes: Double?
    var sleepHours: Double?
    var restingHR: Double?
    var id: Date { date }
}

struct WorkoutBrief: Identifiable, Hashable {
    let id = UUID()
    let end: Date
    let name: String
    let minutes: Int
}

@MainActor
final class HealthStore: ObservableObject {
    @Published var days: [DaySummary] = []
    @Published var workouts: [WorkoutBrief] = []
    @Published var latestWeightKg: Double?
    @Published var isLoading = false
    @Published var statusMessage: String?

    private let store = HKHealthStore()
    private let calendar = Calendar.current

    var today: DaySummary? { days.last }

    var weekStepAverage: Int? {
        let values = days.compactMap(\.steps)
        guard !values.isEmpty else { return nil }
        return Int(values.reduce(0, +) / Double(values.count))
    }

    private var readTypes: Set<HKObjectType> {
        var set = Set<HKObjectType>()
        let ids: [HKQuantityTypeIdentifier] = [
            .stepCount, .activeEnergyBurned, .appleExerciseTime, .restingHeartRate, .bodyMass
        ]
        for id in ids {
            if let type = HKObjectType.quantityType(forIdentifier: id) {
                set.insert(type)
            }
        }
        if let sleep = HKObjectType.categoryType(forIdentifier: .sleepAnalysis) {
            set.insert(sleep)
        }
        set.insert(HKObjectType.workoutType())
        return set
    }

    func connectAndLoad() async {
        guard HKHealthStore.isHealthDataAvailable() else {
            statusMessage = "Health data is not available on this device."
            return
        }
        isLoading = true
        defer { isLoading = false }
        do {
            try await store.requestAuthorization(toShare: [], read: readTypes)
        } catch {
            statusMessage = "Health access failed: \(error.localizedDescription)"
            return
        }
        await reload()
    }

    func refresh() async {
        guard HKHealthStore.isHealthDataAvailable() else { return }
        isLoading = true
        defer { isLoading = false }
        await reload()
    }

    func summaryText() -> String {
        var lines = days.map { day -> String in
            let date = day.date.formatted(.dateTime.weekday(.abbreviated).month(.abbreviated).day())
            let steps = day.steps.map { Int($0).formatted() } ?? "n/a"
            let calories = day.activeCalories.map { "\(Int($0))" } ?? "n/a"
            let exercise = day.exerciseMinutes.map { "\(Int($0))" } ?? "n/a"
            let sleep = day.sleepHours.map { String(format: "%.1f", $0) } ?? "n/a"
            let heart = day.restingHR.map { "\(Int($0))" } ?? "n/a"
            return "\(date): steps \(steps), active kcal \(calories), exercise min \(exercise), sleep h \(sleep), resting HR \(heart)"
        }
        if workouts.isEmpty {
            lines.append("Workouts in the last 7 days: none")
        } else {
            let items = workouts.map { workout in
                let when = workout.end.formatted(.dateTime.weekday(.abbreviated))
                return "\(workout.name) \(workout.minutes) min (\(when))"
            }
            lines.append("Workouts: " + items.joined(separator: ", "))
        }
        if let kg = latestWeightKg {
            lines.append("Latest weight: \(Self.weightText(kg: kg))")
        }
        return lines.joined(separator: "\n")
    }

    static func weightText(kg: Double) -> String {
        let formatter = MeasurementFormatter()
        formatter.unitStyle = .medium
        formatter.unitOptions = .naturalScale
        return formatter.string(from: Measurement(value: kg, unit: UnitMass.kilograms))
    }

    private func reload() async {
        let today = calendar.startOfDay(for: Date())
        guard let start = calendar.date(byAdding: .day, value: -6, to: today) else { return }

        async let steps = dailyStats(.stepCount, unit: .count(), option: .cumulativeSum, start: start)
        async let energy = dailyStats(.activeEnergyBurned, unit: .kilocalorie(), option: .cumulativeSum, start: start)
        async let exercise = dailyStats(.appleExerciseTime, unit: .minute(), option: .cumulativeSum, start: start)
        async let resting = dailyStats(
            .restingHeartRate,
            unit: HKUnit.count().unitDivided(by: .minute()),
            option: .discreteAverage,
            start: start
        )
        async let sleep = sleepHoursByMorning(start: start)
        async let recent = recentWorkouts(start: start)
        async let weightKg = latestWeight()

        let (stepMap, energyMap, exerciseMap, restingMap, sleepMap, workoutList, weight) = await (
            steps, energy, exercise, resting, sleep, recent, weightKg
        )
        var out: [DaySummary] = []
        for offset in 0..<7 {
            guard let date = calendar.date(byAdding: .day, value: offset, to: start) else { continue }
            out.append(DaySummary(
                date: date,
                steps: stepMap[date],
                activeCalories: energyMap[date],
                exerciseMinutes: exerciseMap[date],
                sleepHours: sleepMap[date],
                restingHR: restingMap[date]
            ))
        }
        days = out
        workouts = workoutList
        latestWeightKg = weight

        let anyData = out.contains { $0.steps != nil || $0.sleepHours != nil || $0.activeCalories != nil } || !loaded.5.isEmpty
        if anyData {
            statusMessage = nil
        } else {
            var message = "No Health data yet. Allow access when asked, or turn it on in Settings, Health, Data Access and Devices, Health Coach."
            #if targetEnvironment(simulator)
            message += " The simulator usually has no Health samples. Run this on a real device."
            #endif
            statusMessage = message
        }
    }

    private func dailyStats(
        _ identifier: HKQuantityTypeIdentifier,
        unit: HKUnit,
        option: HKStatisticsOptions,
        start: Date
    ) async -> [Date: Double] {
        guard let type = HKQuantityType.quantityType(forIdentifier: identifier) else { return [:] }
        let store = self.store
        let calendar = self.calendar
        return await withCheckedContinuation { continuation in
            let predicate = HKQuery.predicateForSamples(withStart: start, end: Date(), options: .strictStartDate)
            let query = HKStatisticsCollectionQuery(
                quantityType: type,
                quantitySamplePredicate: predicate,
                options: option,
                anchorDate: start,
                intervalComponents: DateComponents(day: 1)
            )
            query.initialResultsHandler = { _, results, _ in
                var values: [Date: Double] = [:]
                results?.enumerateStatistics(from: start, to: Date()) { statistics, _ in
                    let quantity = option.contains(.cumulativeSum) ? statistics.sumQuantity() : statistics.averageQuantity()
                    if let value = quantity?.doubleValue(for: unit) {
                        values[calendar.startOfDay(for: statistics.startDate)] = value
                    }
                }
                continuation.resume(returning: values)
            }
            store.execute(query)
        }
    }

    private func sleepHoursByMorning(start: Date) async -> [Date: Double] {
        guard let type = HKObjectType.categoryType(forIdentifier: .sleepAnalysis) else { return [:] }
        let store = self.store
        let calendar = self.calendar
        let from = calendar.date(byAdding: .hour, value: -12, to: start) ?? start
        return await withCheckedContinuation { continuation in
            let predicate = HKQuery.predicateForSamples(withStart: from, end: Date(), options: [])
            let query = HKSampleQuery(sampleType: type, predicate: predicate, limit: HKObjectQueryNoLimit, sortDescriptors: nil) { _, samples, _ in
                let asleep = Set(HKCategoryValueSleepAnalysis.allAsleepValues.map(\.rawValue))
                var grouped: [Date: [ClosedRange<Date>]] = [:]
                for sample in samples as? [HKCategorySample] ?? [] where asleep.contains(sample.value) && sample.endDate >= sample.startDate {
                    let morning = calendar.startOfDay(for: sample.endDate)
                    grouped[morning, default: []].append(sample.startDate...sample.endDate)
                }
                var hours: [Date: Double] = [:]
                for (morning, ranges) in grouped {
                    hours[morning] = Self.mergedHours(ranges)
                }
                continuation.resume(returning: hours)
            }
            store.execute(query)
        }
    }

    private func recentWorkouts(start: Date) async -> [WorkoutBrief] {
        let store = self.store
        return await withCheckedContinuation { continuation in
            let predicate = HKQuery.predicateForSamples(withStart: start, end: Date(), options: .strictStartDate)
            let sort = NSSortDescriptor(key: HKSampleSortIdentifierEndDate, ascending: false)
            let query = HKSampleQuery(
                sampleType: HKObjectType.workoutType(),
                predicate: predicate,
                limit: 8,
                sortDescriptors: [sort]
            ) { _, samples, _ in
                let briefs = (samples as? [HKWorkout] ?? []).map { workout in
                    WorkoutBrief(
                        end: workout.endDate,
                        name: Self.workoutName(workout.workoutActivityType),
                        minutes: max(1, Int((workout.duration / 60).rounded()))
                    )
                }
                continuation.resume(returning: briefs)
            }
            store.execute(query)
        }
    }

    private func latestWeight() async -> Double? {
        guard let type = HKQuantityType.quantityType(forIdentifier: .bodyMass) else { return nil }
        let store = self.store
        return await withCheckedContinuation { continuation in
            let sort = NSSortDescriptor(key: HKSampleSortIdentifierEndDate, ascending: false)
            let query = HKSampleQuery(sampleType: type, predicate: nil, limit: 1, sortDescriptors: [sort]) { _, samples, _ in
                let kilograms = (samples?.first as? HKQuantitySample)?.quantity.doubleValue(for: .gramUnit(with: .kilo))
                continuation.resume(returning: kilograms)
            }
            store.execute(query)
        }
    }

    private static func mergedHours(_ ranges: [ClosedRange<Date>]) -> Double {
        let sorted = ranges.sorted { $0.lowerBound < $1.lowerBound }
        guard var current = sorted.first else { return 0 }
        var total: TimeInterval = 0
        for range in sorted.dropFirst() {
            if range.lowerBound <= current.upperBound {
                current = current.lowerBound...max(current.upperBound, range.upperBound)
            } else {
                total += current.upperBound.timeIntervalSince(current.lowerBound)
                current = range
            }
        }
        total += current.upperBound.timeIntervalSince(current.lowerBound)
        return total / 3600
    }

    private static func workoutName(_ type: HKWorkoutActivityType) -> String {
        switch type {
        case .running: return "Run"
        case .walking: return "Walk"
        case .cycling: return "Cycle"
        case .swimming: return "Swim"
        case .hiking: return "Hike"
        case .yoga: return "Yoga"
        case .traditionalStrengthTraining, .functionalStrengthTraining: return "Strength"
        case .highIntensityIntervalTraining: return "HIIT"
        case .rowing: return "Row"
        case .elliptical: return "Elliptical"
        case .dance: return "Dance"
        default: return "Workout"
        }
    }
}
