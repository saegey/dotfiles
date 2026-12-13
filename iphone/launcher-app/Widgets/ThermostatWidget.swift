import AppIntents
import SwiftUI
import WidgetKit

// MARK: Buttons

/// Moves the target by whole thermostat steps. Runs in the widget, without opening an app.
struct ThermostatStepIntent: AppIntent {
    static var title: LocalizedStringResource = "Change Thermostat Target"
    static var isDiscoverable = false

    @Parameter(title: "Steps") var steps: Int

    init() {}
    init(steps: Int) { self.steps = steps }

    func perform() async throws -> some IntentResult {
        let home = try HomeAssistant()
        let state = try await home.thermostat()
        guard let target = state.target else { return .result() }  // heat/cool range modes have no single target
        var next = target + Double(steps) * state.step
        if let min = state.min { next = Swift.max(next, min) }
        if let max = state.max { next = Swift.min(next, max) }
        try await home.call("climate", "set_temperature", ["entity_id": home.config.thermostat, "temperature": next])
        ThermostatCache.save(try await home.thermostat { $0.target == next })
        return .result()
    }
}

struct ThermostatPresetIntent: AppIntent {
    static var title: LocalizedStringResource = "Set Thermostat Preset"
    static var isDiscoverable = false

    @Parameter(title: "Preset") var preset: String

    init() {}
    init(preset: String) { self.preset = preset }

    func perform() async throws -> some IntentResult {
        let home = try HomeAssistant()
        try await home.call("climate", "set_preset_mode", ["entity_id": home.config.thermostat, "preset_mode": preset])
        ThermostatCache.save(try await home.thermostat { $0.preset == preset })
        return .result()
    }
}

// MARK: Timeline

struct ThermostatEntry: TimelineEntry {
    let date: Date
    let state: ThermostatState?
    /// Why the numbers aren't live, if they aren't.
    let problem: String?
}

struct ThermostatProvider: TimelineProvider {
    func placeholder(in context: Context) -> ThermostatEntry {
        ThermostatEntry(date: .now, state: ThermostatState(current: 68, target: 70, mode: "heat", action: "heating",
                                                           preset: "home", presets: ["home", "away", "sleep"], step: 1),
                        problem: nil)
    }

    func getSnapshot(in context: Context, completion: @escaping (ThermostatEntry) -> Void) {
        Task { completion(await entry()) }
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<ThermostatEntry>) -> Void) {
        Task { completion(Timeline(entries: [await entry()], policy: .after(.now.addingTimeInterval(15 * 60)))) }
    }

    private func entry() async -> ThermostatEntry {
        do {
            let state = try await HomeAssistant().thermostat()
            ThermostatCache.save(state)
            return ThermostatEntry(date: .now, state: state, problem: nil)
        } catch HomeAssistantError.noToken {
            return ThermostatEntry(date: .now, state: nil, problem: "open Launchers\nto add a token")
        } catch {
            return ThermostatEntry(date: .now, state: ThermostatCache.load(), problem: "offline")
        }
    }
}

// MARK: Widget

/// The main thermostat from Home Assistant: inside temperature, target, and buttons to nudge it.
struct ThermostatWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "Thermostat", provider: ThermostatProvider()) { entry in
            ThermostatView(entry: entry)
                .containerBackground(.black, for: .widget)
        }
        .configurationDisplayName("Thermostat")
        .description("Home Assistant thermostat: temperature, target, and buttons to change them.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}

struct ThermostatView: View {
    @Environment(\.widgetFamily) private var family
    let entry: ThermostatEntry

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack {
                dim("THERMOSTAT").tracking(2.5).widgetAccentable()
                Spacer()
                if let problem = entry.problem, entry.state != nil { dim(problem) }
            }
            if let state = entry.state {
                if family == .systemMedium {
                    HStack(alignment: .top, spacing: 16) {
                        reading(state)
                        Spacer(minLength: 0)
                        presets(state)
                    }
                } else {
                    reading(state)
                }
                Spacer(minLength: 6)
                stepper(state)
            } else {
                Spacer(minLength: 6)
                Text(entry.problem ?? "")
                    .font(.launcher(size: 15))
                    .foregroundStyle(.white.opacity(0.7))
                Spacer(minLength: 0)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }

    private func reading(_ state: ThermostatState) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(state.current.map { "\(Self.degrees($0))°" } ?? "–")
                .font(.launcher(size: 44))
                .foregroundStyle(.white)
                .lineLimit(1)
                .minimumScaleFactor(0.6)
            dim(Self.targetLine(state))
            if family == .systemSmall, let preset = state.preset { dim(preset) }
        }
    }

    private func presets(_ state: ThermostatState) -> some View {
        VStack(alignment: .trailing, spacing: 4) {
            ForEach(state.presets.filter { $0 != "none" }.prefix(4), id: \.self) { preset in
                Button(intent: ThermostatPresetIntent(preset: preset)) {
                    Text(preset)
                        .font(.launcher(size: 17))
                        .foregroundStyle(preset == state.preset ? .white : .white.opacity(0.4))
                        .frame(minWidth: 70, alignment: .trailing)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func stepper(_ state: ThermostatState) -> some View {
        HStack(spacing: 8) {
            step("−", -1)
            step("+", 1)
        }
        .disabled(state.target == nil)
        .opacity(state.target == nil ? 0.3 : 1)
    }

    private func step(_ label: String, _ steps: Int) -> some View {
        Button(intent: ThermostatStepIntent(steps: steps)) {
            Text(label)
                .font(.launcher(size: 22))
                .foregroundStyle(.white)
                .frame(maxWidth: .infinity, minHeight: 34)
                .background(.white.opacity(0.12), in: RoundedRectangle(cornerRadius: 10))
        }
        .buttonStyle(.plain)
    }

    private func dim(_ text: String) -> Text {
        Text(text).font(.launcher(size: 12)).foregroundStyle(.white.opacity(0.45))
    }

    static func degrees(_ value: Double) -> String {
        value.rounded() == value ? String(Int(value)) : String(format: "%.1f", value)
    }

    /// "→ 70° · heating", or the range in heat/cool mode, or the mode when off.
    static func targetLine(_ state: ThermostatState) -> String {
        let target: String? = if let value = state.target {
            "→ \(degrees(value))°"
        } else if let low = state.low, let high = state.high {
            "\(degrees(low))–\(degrees(high))°"
        } else {
            nil
        }
        let action = (state.action ?? state.mode).replacingOccurrences(of: "_", with: " ")
        return [target, action].compactMap { $0 }.joined(separator: " · ")
    }
}
