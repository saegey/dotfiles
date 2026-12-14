import SwiftUI
import WidgetKit

struct ActivityEntry: TimelineEntry {
    let date: Date
    let snapshot: ActivitySnapshot?
}

/// Redraws at each midnight so the week and month roll over; the app reloads it after reading Health.
struct ActivityProvider: TimelineProvider {
    func placeholder(in context: Context) -> ActivityEntry { ActivityEntry(date: .now, snapshot: nil) }

    func getSnapshot(in context: Context, completion: @escaping (ActivityEntry) -> Void) {
        completion(ActivityEntry(date: .now, snapshot: ActivityStore.load()))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<ActivityEntry>) -> Void) {
        let snapshot = ActivityStore.load()
        let calendar = Calendar.current
        let midnights = (1...7).compactMap { calendar.date(byAdding: .day, value: $0, to: calendar.startOfDay(for: .now)) }
        let entries = [ActivityEntry(date: .now, snapshot: snapshot)] + midnights.map { ActivityEntry(date: $0, snapshot: snapshot) }
        completion(Timeline(entries: entries, policy: .atEnd))
    }
}

/// Running and cycling miles this week and month, from Apple Health.
struct ActivityWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "Activity", provider: ActivityProvider()) { entry in
            ActivityView(entry: entry)
                .containerBackground(.black, for: .widget)
                .widgetURL(URL(string: "x-apple-health://"))
        }
        .configurationDisplayName("Activity")
        .description("Running and cycling miles this week and month, from Apple Health.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}

struct ActivityView: View {
    @Environment(\.widgetFamily) private var family
    let entry: ActivityEntry

    private var totals: ActivityTotals { ActivityTotals(entry.snapshot?.records ?? [], at: entry.date) }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Text(family == .systemSmall ? "THIS WEEK" : "ACTIVITY")
                .font(.launcher(size: 12))
                .tracking(2.5)
                .foregroundStyle(.white.opacity(0.45))
                .widgetAccentable()
            Spacer(minLength: 6)
            if entry.snapshot == nil {
                Text("open Launchers\nto allow Health")
                    .font(.launcher(size: 17))
                    .foregroundStyle(.white.opacity(0.7))
                Spacer(minLength: 0)
            } else if family == .systemSmall {
                small
            } else {
                medium
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }

    private var small: some View {
        VStack(alignment: .leading, spacing: 4) {
            row("run", totals.week[.run])
            row("ride", totals.week[.ride])
            Spacer(minLength: 0)
            footnote("miles")
        }
    }

    private var medium: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 0) {
                Text("").frame(width: 70, alignment: .leading)
                column("week")
                column("month")
            }
            .font(.launcher(size: 12))
            .foregroundStyle(.white.opacity(0.45))
            ForEach([ActivityRecord.Kind.run, .ride], id: \.self) { kind in
                HStack(spacing: 0) {
                    Text(kind.rawValue).frame(width: 70, alignment: .leading)
                    column(Self.miles(totals.week[kind]))
                    column(Self.miles(totals.month[kind]))
                }
                .font(.launcher(size: 24))
                .foregroundStyle(.white)
            }
            Spacer(minLength: 0)
            footnote(lastLine)
        }
    }

    private func row(_ label: String, _ miles: Double?) -> some View {
        HStack(alignment: .firstTextBaseline) {
            Text(label)
            Spacer(minLength: 4)
            Text(Self.miles(miles))
        }
        .font(.launcher(size: 24))
        .foregroundStyle(.white)
    }

    private func column(_ text: String) -> some View {
        Text(text).frame(maxWidth: .infinity, alignment: .trailing)
    }

    private func footnote(_ text: String) -> some View {
        Text(text)
            .font(.launcher(size: 12))
            .foregroundStyle(.white.opacity(0.45))
            .lineLimit(1)
    }

    private var lastLine: String {
        guard let last = totals.last else { return "no runs or rides in the last two months" }
        let day = last.start.formatted(.dateTime.weekday(.abbreviated)).lowercased()
        return "last \(last.kind.rawValue) \(Self.miles(last.meters / ActivityTotals.metersPerMile)) mi · \(day)"
    }

    static func miles(_ value: Double?) -> String {
        guard let value, value > 0 else { return "–" }
        return value >= 100 ? String(Int(value.rounded())) : String(format: "%.1f", value)
    }
}
