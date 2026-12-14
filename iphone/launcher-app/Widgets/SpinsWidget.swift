import SwiftUI
import WidgetKit

/// Where to read spins, from the bundled iphone/dashboard.json.
struct GroovenetConfig: Decodable {
    let server: URL
    let friendID: Int
    let launcher: String

    enum CodingKeys: String, CodingKey {
        case server, launcher
        case friendID = "friend_id"
    }

    static func load() -> GroovenetConfig? {
        struct File: Decodable { let groovenet: GroovenetConfig }
        guard let url = Bundle.main.url(forResource: "dashboard", withExtension: "json"),
              let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(File.self, from: data).groovenet
    }
}

/// This month's GrooveNet recap: each value with last month's whole-month figure.
struct SpinStats: Codable {
    struct Pair: Codable { let value: Double; let previous: Double }
    let spins: Pair
    let hours: Pair
    let recordsPulled: Pair
    let newToRotation: Pair

    enum CodingKeys: String, CodingKey {
        case spins, hours
        case recordsPulled = "records_pulled"
        case newToRotation = "new_to_rotation"
    }
}

struct SpinsEntry: TimelineEntry {
    let date: Date
    let stats: SpinStats?
    /// True when the server couldn't be reached and the numbers are the last ones saved.
    let stale: Bool
}

struct SpinsProvider: TimelineProvider {
    static let cacheKey = "spins.v1"

    func placeholder(in context: Context) -> SpinsEntry { SpinsEntry(date: .now, stats: nil, stale: false) }

    func getSnapshot(in context: Context, completion: @escaping (SpinsEntry) -> Void) {
        Task { completion(await entry()) }
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<SpinsEntry>) -> Void) {
        Task {
            let entry = await entry()
            completion(Timeline(entries: [entry], policy: .after(.now.addingTimeInterval(30 * 60))))
        }
    }

    private func entry() async -> SpinsEntry {
        if let stats = await fetch() {
            if let data = try? JSONEncoder().encode(stats) { ActivityStore.defaults?.set(data, forKey: Self.cacheKey) }
            return SpinsEntry(date: .now, stats: stats, stale: false)
        }
        let cached = ActivityStore.defaults?.data(forKey: Self.cacheKey)
            .flatMap { try? JSONDecoder().decode(SpinStats.self, from: $0) }
        return SpinsEntry(date: .now, stats: cached, stale: true)
    }

    private func fetch() async -> SpinStats? {
        guard let config = GroovenetConfig.load(),
              var components = URLComponents(url: config.server.appending(path: "api/spins/recap"),
                                             resolvingAgainstBaseURL: false) else { return nil }
        let parts = Calendar.current.dateComponents([.year, .month], from: .now)  // local month, not UTC
        let month = String(format: "%04d-%02d", parts.year ?? 0, parts.month ?? 0)
        components.queryItems = [URLQueryItem(name: "friend_id", value: String(config.friendID)),
                                 URLQueryItem(name: "month", value: month)]
        guard let url = components.url else { return nil }
        struct Response: Decodable { let stats: SpinStats }
        var request = URLRequest(url: url, timeoutInterval: 10)
        request.cachePolicy = .reloadIgnoringLocalCacheData
        guard let (data, response) = try? await URLSession.shared.data(for: request),
              (response as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        return try? JSONDecoder().decode(Response.self, from: data).stats
    }
}

/// GrooveNet spins this month, from the GrooveNet server. Tapping opens the GrooveNet app.
struct SpinsWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "Spins", provider: SpinsProvider()) { entry in
            SpinsView(entry: entry)
                .containerBackground(.black, for: .widget)
                .widgetURL(GroovenetConfig.load().map { Launchers.appLink(for: $0.launcher) })
        }
        .configurationDisplayName("Spins")
        .description("GrooveNet spins this month, compared with last month.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}

struct SpinsView: View {
    @Environment(\.widgetFamily) private var family
    let entry: SpinsEntry

    private static func month(_ offset: Int, of date: Date) -> String {
        let shifted = Calendar.current.date(byAdding: .month, value: offset, to: date) ?? date
        return shifted.formatted(.dateTime.month(.abbreviated)).lowercased()
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack {
                dim("SPINS · \(Self.month(0, of: entry.date).uppercased())").tracking(2.5).widgetAccentable()
                Spacer()
                if entry.stale { dim("offline") }
            }
            if let stats = entry.stats {
                HStack(alignment: .bottom) {
                    VStack(alignment: .leading, spacing: 2) {
                        Spacer(minLength: 0)
                        Text(Self.number(stats.spins.value))
                            .font(.launcher(size: family == .systemSmall ? 46 : 54))
                            .foregroundStyle(.white)
                            .minimumScaleFactor(0.6)
                            .lineLimit(1)
                        dim("\(Self.number(stats.spins.previous)) in \(Self.month(-1, of: entry.date))")
                    }
                    if family == .systemMedium {
                        Spacer(minLength: 12)
                        VStack(alignment: .trailing, spacing: 6) {
                            stat(Self.hours(stats.hours.value), "hours")
                            stat(Self.number(stats.recordsPulled.value), "records")
                            stat(Self.number(stats.newToRotation.value), "new")
                        }
                    }
                }
            } else {
                Spacer(minLength: 6)
                Text("can't reach\nGrooveNet")
                    .font(.launcher(size: 17))
                    .foregroundStyle(.white.opacity(0.7))
                Spacer(minLength: 0)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }

    private func stat(_ value: String, _ label: String) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 8) {
            Text(value).font(.launcher(size: 22)).foregroundStyle(.white)
            Text(label).font(.launcher(size: 12)).foregroundStyle(.white.opacity(0.45))
                .frame(width: 56, alignment: .leading)
        }
    }

    private func dim(_ text: String) -> Text {
        Text(text).font(.launcher(size: 12)).foregroundStyle(.white.opacity(0.45))
    }

    static func number(_ value: Double) -> String { String(Int(value.rounded())) }
    static func hours(_ value: Double) -> String { String(format: "%.1f", value) }
}
