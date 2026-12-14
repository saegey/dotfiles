import Foundation

/// One running or cycling workout, as saved by the app for the Activity widget.
struct ActivityRecord: Codable, Hashable {
    enum Kind: String, Codable { case run, ride }
    let kind: Kind
    let start: Date
    let end: Date
    let meters: Double
}

/// What the app read from Apple Health. The widget totals it when it draws, so week and month
/// roll over on time even if Health hasn't been read since.
struct ActivitySnapshot: Codable {
    var updated: Date
    var records: [ActivityRecord]
}

/// Shared between the app and its widgets through the App Group named in Info.plist (AppGroup).
enum ActivityStore {
    static let key = "activity.v1"

    static var defaults: UserDefaults? {
        (Bundle.main.object(forInfoDictionaryKey: "AppGroup") as? String).flatMap(UserDefaults.init(suiteName:))
    }

    static func load() -> ActivitySnapshot? {
        guard let data = defaults?.data(forKey: key) else { return nil }
        return try? JSONDecoder().decode(ActivitySnapshot.self, from: data)
    }

    static func save(_ snapshot: ActivitySnapshot) {
        guard let data = try? JSONEncoder().encode(snapshot) else { return }
        defaults?.set(data, forKey: key)
    }
}

/// Week and month distance per kind, in miles, and the latest workout.
struct ActivityTotals {
    static let metersPerMile = 1609.344

    let week: [ActivityRecord.Kind: Double]
    let month: [ActivityRecord.Kind: Double]
    let last: ActivityRecord?

    /// Training weeks run Monday to Sunday, whatever the region's calendar says.
    static var calendar: Calendar {
        var calendar = Calendar.current
        calendar.firstWeekday = 2
        return calendar
    }

    init(_ records: [ActivityRecord], at date: Date, calendar: Calendar = ActivityTotals.calendar) {
        let weekStart = calendar.dateInterval(of: .weekOfYear, for: date)?.start ?? date
        let monthStart = calendar.dateInterval(of: .month, for: date)?.start ?? date
        func miles(since start: Date) -> [ActivityRecord.Kind: Double] {
            records.filter { $0.start >= start && $0.start <= date }
                .reduce(into: [:]) { $0[$1.kind, default: 0] += $1.meters / Self.metersPerMile }
        }
        week = miles(since: weekStart)
        month = miles(since: monthStart)
        last = records.filter { $0.start <= date }.max { $0.start < $1.start }
    }
}
