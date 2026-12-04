import SwiftUI

struct CoachChatView: View {
    @EnvironmentObject private var health: HealthStore
    @EnvironmentObject private var coach: CoachService
    @State private var input = ""

    private var suggestions: [String] {
        #if os(watchOS)
        ["My week", "Sleep", "Workout"]
        #else
        ["How was my week?", "How can I sleep better?", "Plan a short workout", "Am I moving enough?"]
        #endif
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                VStack(spacing: 8) {
                    Text(coach.statusLine)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                    if coach.showsEnginePicker {
                        Picker("Coach model", selection: engineBinding) {
                            Text("On device").tag(CoachEngine.onDevice)
                            Text("Cloud").tag(CoachEngine.cloud)
                        }
                        .pickerStyle(.segmented)
                        .accessibilityLabel("Coach model")
                    }
                }
                .padding(.horizontal)
                .padding(.top, 8)

                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 10) {
                            if coach.messages.isEmpty {
                                VStack(alignment: .leading, spacing: 8) {
                                    Text(emptyPrompt)
                                        .foregroundStyle(.secondary)
                                    ForEach(suggestions, id: \.self) { suggestion in
                                        Button(suggestion) {
                                            Task { await coach.send(suggestion, health: health) }
                                        }
                                        .buttonStyle(.bordered)
                                    }
                                    Button("Today's brief") {
                                        Task { await coach.dailyBrief(health: health) }
                                    }
                                    .buttonStyle(.borderedProminent)
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                            }
                            ForEach(coach.messages) { message in
                                HStack {
                                    if message.isUser { Spacer(minLength: 24) }
                                    Text(message.text)
                                        .font(.body)
                                        .padding(10)
                                        .background(
                                            RoundedRectangle(cornerRadius: 14, style: .continuous)
                                                .fill(message.isUser ? Color.accentColor.opacity(0.28) : Color.primary.opacity(0.08))
                                        )
                                    if !message.isUser { Spacer(minLength: 24) }
                                }
                                .id(message.id)
                            }
                            if coach.isThinking {
                                ProgressView()
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(.vertical, 4)
                            }
                        }
                        .padding(.horizontal)
                        .padding(.vertical, 8)
                    }
                    .onChange(of: coach.messages.count) { _, _ in
                        if let last = coach.messages.last {
                            withAnimation { proxy.scrollTo(last.id, anchor: .bottom) }
                        }
                    }
                }

                HStack(alignment: .center, spacing: 8) {
                    TextField("Ask your coach", text: $input)
                        #if os(iOS)
                        .textFieldStyle(.roundedBorder)
                        #endif
                        #if !os(watchOS)
                        .submitLabel(.send)
                        #endif
                        .onSubmit(sendNow)
                    Button(action: sendNow) {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.title2)
                    }
                    .accessibilityLabel("Send")
                    .disabled(input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || coach.isThinking)
                }
                .padding(.horizontal)
                .padding(.vertical, 8)
            }
            .navigationTitle("Coach")
        }
    }

    private var emptyPrompt: String {
        #if os(watchOS)
        "Ask about your week."
        #else
        "Ask about the last week of steps, sleep, workouts, or what to do tomorrow."
        #endif
    }

    private var engineBinding: Binding<CoachEngine> {
        Binding(
            get: { coach.engine == .cloud ? .cloud : .onDevice },
            set: { coach.select($0) }
        )
    }

    private func sendNow() {
        let text = input
        input = ""
        Task { await coach.send(text, health: health) }
    }
}
