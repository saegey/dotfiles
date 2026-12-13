import HealthKit
import WidgetKit

/// Reads running and cycling workouts from Apple Health and saves them for the Activity widget.
/// Widgets can't read Health reliably themselves, so the app does it: when it opens, and when
/// Health wakes it after a new workout is saved.
final class HealthSync {
    static let shared = HealthSync()

    private let store = HKHealthStore()
    private let workouts = HKObjectType.workoutType()
    private let running = HKQuantityType(.distanceWalkingRunning)
    private let cycling = HKQuantityType(.distanceCycling)
    private var observing = false

    var available: Bool { HKHealthStore.isHealthDataAvailable() }

    /// Asks for read access (iOS only shows the sheet the first time), then reads.
    func requestAccess() async {
        guard available else { return }
        try? await store.requestAuthorization(toShare: [], read: [workouts, running, cycling])
        startObserving()
        await refresh()
    }

    /// Wakes the app in the background when a workout is added. Call at every launch.
    func startObserving() {
        guard available, !observing else { return }
        observing = true
        let query = HKObserverQuery(sampleType: workouts, predicate: nil) { [weak self] _, done, _ in
            Task {
                await self?.refresh()
                done()
            }
        }
        store.execute(query)
        store.enableBackgroundDelivery(for: workouts, frequency: .immediate) { _, _ in }
    }

    /// Saves the last two months of runs and rides, then reloads the widget.
    func refresh() async {
        guard available else { return }
        let since = Calendar.current.date(byAdding: .day, value: -62, to: .now) ?? .now
        let query = HKSampleQueryDescriptor(
            predicates: [.workout(HKQuery.predicateForSamples(withStart: since, end: nil))],
            sortDescriptors: [SortDescriptor(\.startDate)]
        )
        // Health is locked with the phone; try again at the next unlock or wake.
        guard let found = try? await query.result(for: store) else { return }
        ActivityStore.save(ActivitySnapshot(updated: .now, records: Self.deduplicated(found.compactMap(record))))
        WidgetCenter.shared.reloadTimelines(ofKind: "Activity")
    }

    private func record(_ workout: HKWorkout) -> ActivityRecord? {
        let kind: ActivityRecord.Kind, type: HKQuantityType
        switch workout.workoutActivityType {
        case .running: (kind, type) = (.run, running)
        case .cycling: (kind, type) = (.ride, cycling)
        default: return nil
        }
        guard let meters = workout.statistics(for: type)?.sumQuantity()?.doubleValue(for: .meter()), meters > 0
        else { return nil }
        return ActivityRecord(kind: kind, start: workout.startDate, end: workout.endDate, meters: meters)
    }

    /// The same ride saved by several apps (Garmin Connect, Strava, the Watch) overlaps in time:
    /// keep the longest of each overlapping group.
    static func deduplicated(_ records: [ActivityRecord]) -> [ActivityRecord] {
        var kept: [ActivityRecord] = []
        for record in records.sorted(by: { $0.start < $1.start }) {
            if let index = kept.lastIndex(where: { $0.kind == record.kind && record.start < $0.end && $0.start < record.end }) {
                if record.meters > kept[index].meters { kept[index] = record }
            } else {
                kept.append(record)
            }
        }
        return kept
    }
}
