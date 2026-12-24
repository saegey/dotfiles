import AppIntents
import HealthKit

@MainActor
final class WeightHealthSync {
    static let shared = WeightHealthSync()

    private let store = HKHealthStore()
    private let bodyMass = HKQuantityType(.bodyMass)

    func requestAccess() async throws {
        guard HKHealthStore.isHealthDataAvailable() else { throw SyncError.healthUnavailable }
        try await store.requestAuthorization(toShare: [bodyMass], read: [])
    }

    func saveLatest() async throws {
        guard HKHealthStore.isHealthDataAvailable() else { throw SyncError.healthUnavailable }
        guard store.authorizationStatus(for: bodyMass) == .sharingAuthorized else {
            throw SyncError.writeAccessNeeded
        }

        let home = try HomeAssistant()
        let reading = try await home.weighIn()
        guard let recordedAt = reading.recordedAt else { throw SyncError.missingTimestamp }
        let unit: HKUnit
        switch reading.unit?.lowercased() {
        case "kg": unit = .gramUnit(with: .kilo)
        case "g": unit = .gram()
        case "lb", "lbs": unit = .pound()
        case "oz": unit = .ounce()
        default: throw SyncError.unsupportedUnit
        }

        guard let sensor = home.config.weighIn?.weight else { throw HomeAssistantError.noWeighInSensors }
        let milliseconds = Int64((recordedAt.timeIntervalSince1970 * 1_000).rounded())
        let sample = HKQuantitySample(
            type: bodyMass, quantity: HKQuantity(unit: unit, doubleValue: reading.weight),
            start: recordedAt, end: recordedAt,
            metadata: [HKMetadataKeySyncIdentifier: "home-assistant.\(sensor).\(milliseconds)",
                       HKMetadataKeySyncVersion: 1]
        )
        try await store.save(sample)
    }

    private enum SyncError: LocalizedError {
        case healthUnavailable, writeAccessNeeded, missingTimestamp, unsupportedUnit

        var errorDescription: String? {
            switch self {
            case .healthUnavailable: "Apple Health is unavailable on this device"
            case .writeAccessNeeded: "Allow Launchers to write Weight in Apple Health"
            case .missingTimestamp: "No weigh-in time is available to import"
            case .unsupportedUnit: "The scale’s weight unit is missing or unsupported"
            }
        }
    }
}

struct SyncWeighInIntent: AppIntent {
    static var title: LocalizedStringResource = "Sync Latest Weigh-In"
    static var description = IntentDescription("Save the latest Home Assistant scale reading to Apple Health.")

    func perform() async throws -> some IntentResult {
        try await WeightHealthSync.shared.saveLatest()
        return .result()
    }
}
