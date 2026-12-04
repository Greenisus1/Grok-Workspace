import Foundation
import FoundationModels

enum CoachEngine: String, CaseIterable, Identifiable {
    case onDevice
    case cloud
    case local

    var id: String { rawValue }

    var title: String {
        switch self {
        case .onDevice: return "On device"
        case .cloud: return "Cloud"
        case .local: return "Local tips"
        }
    }
}

struct ChatMessage: Identifiable, Equatable {
    let id = UUID()
    let isUser: Bool
    var text: String
}

@MainActor
final class CoachService: ObservableObject {
    @Published var messages: [ChatMessage] = []
    @Published var isThinking = false
    @Published private(set) var engine: CoachEngine = .local
    @Published private(set) var onDeviceReady = false
    @Published private(set) var statusLine = "Checking Apple Intelligence..."

    private var session: LanguageModelSession?
    private var sessionEngine: CoachEngine?

    var offersCloud: Bool {
        if #available(iOS 27, watchOS 27, visionOS 27, *) {
            return true
        }
        return false
    }

    var showsEnginePicker: Bool {
        onDeviceReady && offersCloud
    }

    func select(_ engine: CoachEngine) {
        guard engine != self.engine else { return }
        self.engine = engine
        session = nil
        sessionEngine = nil
        updateStatus()
    }

    func prepare() {
        refreshAvailability()
        engine = defaultEngine()
        updateStatus()
    }

    func send(_ text: String, health: HealthStore) async {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty, !isThinking else { return }
        messages.append(ChatMessage(isUser: true, text: trimmed))
        isThinking = true
        defer { isThinking = false }

        if Self.needsUrgentHelp(trimmed) {
            messages.append(ChatMessage(isUser: false, text: Self.urgentHelpText))
            return
        }

        await health.refresh()
        refreshAvailability()
        let reply = await answer(question: trimmed, summary: health.summaryText(), health: health)
        messages.append(ChatMessage(isUser: false, text: reply))
    }

    func dailyBrief(health: HealthStore) async {
        await send("Give me today's coaching brief from my last 7 days.", health: health)
    }

    private func defaultEngine() -> CoachEngine {
        #if os(watchOS)
        return offersCloud ? .cloud : .local
        #else
        if onDeviceReady { return .onDevice }
        if offersCloud { return .cloud }
        return .local
        #endif
    }

    private func refreshAvailability() {
        switch SystemLanguageModel.default.availability {
        case .available:
            onDeviceReady = true
        case .unavailable:
            onDeviceReady = false
        @unknown default:
            onDeviceReady = false
        }
        updateStatus()
    }

    private func updateStatus() {
        switch engine {
        case .onDevice where onDeviceReady:
            statusLine = "On-device Apple Intelligence"
        case .cloud:
            statusLine = "Private Cloud Compute"
        default:
            statusLine = unavailableReason
        }
    }

    private var unavailableReason: String {
        switch SystemLanguageModel.default.availability {
        case .available:
            return "Local tips"
        case .unavailable(let reason):
            switch reason {
            case .deviceNotEligible:
                return "This device can't run the on-device model. Using local tips."
            case .appleIntelligenceNotEnabled:
                return "Turn on Apple Intelligence in Settings for the on-device coach. Using local tips."
            case .modelNotReady:
                return "The on-device model is still downloading. Using local tips."
            @unknown default:
                return "Apple Intelligence is unavailable. Using local tips."
            }
        @unknown default:
            return "Apple Intelligence is unavailable. Using local tips."
        }
    }

    private func answer(question: String, summary: String, health: HealthStore) async -> String {
        switch engine {
        case .local:
            return basicCoaching(question: question, health: health)
        case .onDevice:
            guard onDeviceReady else { return basicCoaching(question: question, health: health) }
            return await modelReply(question: question, summary: summary, health: health)
        case .cloud:
            guard offersCloud else { return basicCoaching(question: question, health: health) }
            return await modelReply(question: question, summary: summary, health: health)
        }
    }

    private func modelReply(question: String, summary: String, health: HealthStore) async -> String {
        let prompt = """
        Apple Health, last 7 days. Use these numbers and do not invent any others:
        \(summary)

        The person is on \(Self.platformName).
        Question: \(question)
        """
        do {
            let response = try await currentSession().respond(to: prompt)
            return response.content
        } catch {
            session = nil
            sessionEngine = nil
            let tips = basicCoaching(question: question, health: health)
            return "The coach model couldn't answer (\(error.localizedDescription)).\n\n\(tips)"
        }
    }

    private func currentSession() -> LanguageModelSession {
        if let session, sessionEngine == engine {
            return session
        }
        let created = makeSession()
        session = created
        sessionEngine = engine
        return created
    }

    private func makeSession() -> LanguageModelSession {
        let instructions = """
        You are a practical health and fitness coach in an app the person already uses. \
        Base every number on the Apple Health block in the latest message. If a value is n/a, say you can't see it. \
        If a value looks physically impossible, say the reading looks off. \
        \(Self.lengthRule) \
        You are not a doctor. Do not diagnose, prescribe, or tell anyone to start or stop medication. \
        For chest pain, trouble breathing, fainting, stroke signs, or a medical emergency, tell them to contact emergency services. \
        If they might be in crisis or talking about self-harm, tell them to contact local emergency services or call or text 988 in the US, and do not give fitness advice. \
        Suggest one or two small next steps.
        """
        if engine == .cloud, #available(iOS 27, watchOS 27, visionOS 27, *) {
            return LanguageModelSession(model: PrivateCloudComputeLanguageModel(), instructions: instructions)
        }
        return LanguageModelSession(instructions: instructions)
    }

    private func basicCoaching(question: String, health: HealthStore) -> String {
        let asked = question.lowercased()
        let days = health.days
        let steps = days.compactMap(\.steps)
        let sleeps = days.compactMap(\.sleepHours)
        let exercise = days.compactMap(\.exerciseMinutes)

        var activity = "I can't see step data yet. Allow Health access, then ask again."
        if !steps.isEmpty {
            let average = Int(steps.reduce(0, +) / Double(steps.count))
            if average < 5000 {
                activity = "You average about \(average.formatted()) steps a day. A 15 minute walk after one meal is a solid next step."
            } else if average < 8000 {
                activity = "You average about \(average.formatted()) steps a day. One longer walk this week gets you closer to 8,000."
            } else {
                activity = "You average about \(average.formatted()) steps a day. Keep that rhythm."
            }
        }

        var sleep = "I can't see sleep data yet. A watch or a sleep schedule in Health would let me coach that."
        if !sleeps.isEmpty {
            let average = sleeps.reduce(0, +) / Double(sleeps.count)
            if average < 7 {
                sleep = String(format: "Sleep averages %.1f hours. Try a consistent lights-out 30 minutes earlier for a week.", average)
            } else {
                sleep = String(format: "Sleep averages %.1f hours. That's a solid base.", average)
            }
        }

        var movement = "You logged \(health.workouts.count) workout\(health.workouts.count == 1 ? "" : "s") in the last 7 days."
        if health.workouts.count < 3 {
            movement += " Two or three 20 minute sessions this week is a reasonable target."
        } else {
            movement += " Leave room for an easy day."
        }
        if !exercise.isEmpty {
            let average = Int(exercise.reduce(0, +) / Double(exercise.count))
            movement += " Exercise time averages \(average) minutes a day."
        }

        var tips = [activity, sleep, movement]
        if asked.contains("sleep") || asked.contains("bed") || asked.contains("tired") {
            tips = [sleep, activity, movement]
        } else if asked.contains("workout") || asked.contains("train") || asked.contains("exercise") || asked.contains("move") {
            tips = [movement, activity, sleep]
        }

        #if os(watchOS)
        return tips.prefix(2).joined(separator: " ")
        #else
        return tips.joined(separator: "\n\n")
        #endif
    }

    private static let urgentHelpText = """
    This needs a person, not a fitness coach. If you might be in danger, contact local emergency services now. \
    In the US you can call or text 988 for the Suicide and Crisis Lifeline.
    """

    private static func needsUrgentHelp(_ text: String) -> Bool {
        let asked = text.lowercased()
        let phrases = [
            "chest pain", "can't breathe", "cannot breathe", "trouble breathing",
            "fainted", "fainting", "stroke", "suicidal", "kill myself", "self-harm", "want to die"
        ]
        return phrases.contains { asked.contains($0) }
    }

    private static var platformName: String {
        #if os(watchOS)
        "Apple Watch"
        #elseif os(visionOS)
        "Apple Vision Pro"
        #else
        "iPhone or iPad"
        #endif
    }

    private static var lengthRule: String {
        #if os(watchOS)
        "Reply in 40 words or fewer, in short sentences that fit a watch."
        #elseif os(visionOS)
        "Reply in under 180 words."
        #else
        "Reply in under 150 words."
        #endif
    }
}
