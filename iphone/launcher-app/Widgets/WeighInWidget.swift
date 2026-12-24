import SwiftUI
import WidgetKit

struct WeighInEntry: TimelineEntry {
    let date: Date
    let reading: WeighInReading?
    let message: String?
}

struct WeighInProvider: TimelineProvider {
    func placeholder(in context: Context) -> WeighInEntry {
        WeighInEntry(date: .now, reading: WeighInReading(weight: 165.4, unit: "lb", recordedAt: .now),
                     message: nil)
    }

    func getSnapshot(in context: Context, completion: @escaping (WeighInEntry) -> Void) {
        if context.isPreview {
            completion(placeholder(in: context))
        } else {
            Task { completion(await entry()) }
        }
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<WeighInEntry>) -> Void) {
        Task {
            let reading = await entry()
            completion(Timeline(entries: [reading], policy: .after(reading.date.addingTimeInterval(15 * 60))))
        }
    }

    private func entry() async -> WeighInEntry {
        do {
            let reading = try await HomeAssistant().weighIn()
            return WeighInEntry(date: .now, reading: reading, message: nil)
        } catch HomeAssistantError.noToken {
            return WeighInEntry(date: .now, reading: nil, message: "Open Launchers to add a token")
        } catch let error as HomeAssistantError {
            return WeighInEntry(date: .now, reading: nil, message: error.localizedDescription)
        } catch {
            return WeighInEntry(date: .now, reading: nil, message: "Reading unavailable")
        }
    }
}

struct WeighInWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "WeighIn", provider: WeighInProvider()) { entry in
            WeighInView(entry: entry)
                .containerBackground(.black, for: .widget)
                .widgetURL(Launchers.weightHealthLink)
        }
        .configurationDisplayName("Weigh-In")
        .description("Your latest scale reading and weigh-in time from Home Assistant.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}

private struct WeighInView: View {
    let entry: WeighInEntry

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("WEIGH-IN")
                .font(.launcher(size: 12))
                .tracking(2.5)
                .foregroundStyle(.white.opacity(0.55))
                .widgetAccentable()
            Spacer(minLength: 4)
            if let reading = entry.reading {
                let pounds = reading.unit?.lowercased() == "kg"
                    ? Measurement(value: reading.weight, unit: UnitMass.kilograms).converted(to: .pounds).value
                    : nil
                let primaryUnit = pounds == nil ? reading.unit : "lb"
                VStack(alignment: .leading, spacing: 5) {
                    HStack(alignment: .firstTextBaseline, spacing: 5) {
                        Text(pounds ?? reading.weight,
                             format: .number.precision(.fractionLength(pounds == nil ? 0...2 : 1...1)))
                            .font(.launcher(size: 38))
                            .lineLimit(1)
                            .minimumScaleFactor(0.55)
                        if let primaryUnit {
                            Text(primaryUnit).font(.launcher(size: 13))
                        }
                    }
                    if pounds != nil {
                        Text("\(reading.weight, format: .number.precision(.fractionLength(0...2))) kg")
                            .font(.launcher(size: 15))
                    }
                    if let date = reading.recordedAt {
                        Text(date, format: .dateTime.month(.abbreviated).day().hour().minute())
                            .font(.launcher(size: 12))
                            .foregroundStyle(.white.opacity(0.65))
                    } else {
                        Text("Time unavailable")
                            .font(.launcher(size: 12))
                            .foregroundStyle(.white.opacity(0.65))
                    }
                }
                .privacySensitive()
            } else if let message = entry.message {
                Text(message)
                    .font(.launcher(size: 14))
                    .foregroundStyle(.white.opacity(0.7))
            }
            Spacer(minLength: 0)
        }
        .foregroundStyle(.white)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }
}
