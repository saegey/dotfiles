import Foundation
import Security

/// Which Home Assistant to talk to, from the bundled iphone/dashboard.json.
struct HomeAssistantConfig: Decodable {
    struct WeighIn: Decodable {
        let weight: String
        let timestamp: String
    }

    let server: URL
    let thermostat: String
    let weighIn: WeighIn?

    enum CodingKeys: String, CodingKey {
        case server, thermostat
        case weighIn = "weigh_in"
    }

    static func load() -> HomeAssistantConfig? {
        struct File: Decodable {
            let homeAssistant: HomeAssistantConfig
            enum CodingKeys: String, CodingKey { case homeAssistant = "home_assistant" }
        }
        guard let url = Bundle.main.url(forResource: "dashboard", withExtension: "json"),
              let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(File.self, from: data).homeAssistant
    }
}

/// The long-lived access token, kept in the Keychain under the App Group so the widget can read it,
/// including while the phone is locked after the first unlock. Never in the repo or the app bundle.
enum HomeAssistantToken {
    private static let service = "home-assistant"

    private static var query: [String: Any] {
        var query: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                    kSecAttrService as String: service,
                                    kSecAttrAccount as String: "token"]
        if let group = Bundle.main.object(forInfoDictionaryKey: "AppGroup") as? String {
            query[kSecAttrAccessGroup as String] = group
        }
        return query
    }

    static func read() -> String? {
        var lookup = query
        lookup[kSecReturnData as String] = true
        var result: AnyObject?
        guard SecItemCopyMatching(lookup as CFDictionary, &result) == errSecSuccess,
              let data = result as? Data else { return nil }
        return String(data: data, encoding: .utf8)
    }

    @discardableResult
    static func save(_ token: String) -> OSStatus {
        SecItemDelete(query as CFDictionary)
        var item = query
        item[kSecValueData as String] = Data(token.utf8)
        item[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlock
        return SecItemAdd(item as CFDictionary, nil)
    }
}

/// A thermostat as Home Assistant reports it.
struct ThermostatState: Codable, Equatable {
    var current: Double?
    var target: Double?
    var low: Double?
    var high: Double?
    var mode: String
    var action: String?
    var preset: String?
    var presets: [String]
    var step: Double
    var min: Double?
    var max: Double?
}

struct WeighInReading {
    let weight: Double
    let unit: String?
    let recordedAt: Date?
}

private struct HomeAssistantSensor: Decodable {
    struct Attributes: Decodable {
        let unitOfMeasurement: String?

        enum CodingKeys: String, CodingKey {
            case unitOfMeasurement = "unit_of_measurement"
        }
    }

    let state: String
    let attributes: Attributes

    var timestamp: Date? {
        let fractional = Date.ISO8601FormatStyle(includingFractionalSeconds: true)
        return (try? fractional.parse(state)) ?? (try? Date.ISO8601FormatStyle().parse(state))
    }
}

enum HomeAssistantError: LocalizedError {
    case notConfigured, noToken, status(Int), unexpected, noWeighInSensors, noWeightReading

    var errorDescription: String? {
        switch self {
        case .notConfigured: "no home_assistant in dashboard.json"
        case .noToken: "no token"
        case .status(401): "token rejected"
        case let .status(code): "HTTP \(code)"
        case .unexpected: "unexpected reply"
        case .noWeighInSensors: "Weigh-in sensors not configured"
        case .noWeightReading: "No weight reading available"
        }
    }
}

/// Home Assistant REST API calls used by the widgets.
struct HomeAssistant {
    let config: HomeAssistantConfig
    private let token: String

    init() throws {
        guard let config = HomeAssistantConfig.load() else { throw HomeAssistantError.notConfigured }
        guard let token = HomeAssistantToken.read(), !token.isEmpty else { throw HomeAssistantError.noToken }
        self.config = config
        self.token = token
    }

    func thermostat() async throws -> ThermostatState {
        let data = try await send("api/states/\(config.thermostat)")
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let attributes = json["attributes"] as? [String: Any] else { throw HomeAssistantError.unexpected }
        func number(_ key: String) -> Double? { (attributes[key] as? NSNumber)?.doubleValue }
        return ThermostatState(
            current: number("current_temperature"),
            target: number("temperature"),
            low: number("target_temp_low"),
            high: number("target_temp_high"),
            mode: json["state"] as? String ?? "unknown",
            action: attributes["hvac_action"] as? String,
            preset: attributes["preset_mode"] as? String,
            presets: attributes["preset_modes"] as? [String] ?? [],
            step: number("target_temp_step") ?? 1,
            min: number("min_temp"),
            max: number("max_temp")
        )
    }

    func call(_ domain: String, _ service: String, _ body: [String: Any]) async throws {
        _ = try await send("api/services/\(domain)/\(service)", body: body)
    }

    func weighIn() async throws -> WeighInReading {
        guard let entities = config.weighIn else { throw HomeAssistantError.noWeighInSensors }
        async let weightSensor = sensor(entities.weight)
        async let timestampSensor = sensor(entities.timestamp)
        let reading = try await weightSensor
        guard let weight = Double(reading.state), weight.isFinite, weight > 0 else {
            throw HomeAssistantError.noWeightReading
        }
        return WeighInReading(weight: weight, unit: reading.attributes.unitOfMeasurement,
                              recordedAt: (try? await timestampSensor)?.timestamp)
    }

    private func sensor(_ entity: String) async throws -> HomeAssistantSensor {
        let data = try await send("api/states/\(entity)")
        return try JSONDecoder().decode(HomeAssistantSensor.self, from: data)
    }

    /// Reads the thermostat until `done` holds, since Home Assistant applies changes asynchronously.
    func thermostat(until done: (ThermostatState) -> Bool) async throws -> ThermostatState {
        var state = try await thermostat()
        for _ in 0..<6 where !done(state) {
            try await Task.sleep(for: .milliseconds(500))
            state = try await thermostat()
        }
        return state
    }

    private func send(_ path: String, body: [String: Any]? = nil) async throws -> Data {
        var request = URLRequest(url: config.server.appending(path: path), timeoutInterval: 10)
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        request.cachePolicy = .reloadIgnoringLocalCacheData
        if let body {
            request.httpMethod = "POST"
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
            request.httpBody = try JSONSerialization.data(withJSONObject: body)
        }
        let (data, response) = try await URLSession.shared.data(for: request)
        let code = (response as? HTTPURLResponse)?.statusCode ?? 0
        guard (200..<300).contains(code) else { throw HomeAssistantError.status(code) }
        return data
    }
}

/// The last thermostat reading, for showing something while Home Assistant can't be reached.
enum ThermostatCache {
    private static let key = "thermostat.v1"

    static func load() -> ThermostatState? {
        ActivityStore.defaults?.data(forKey: key).flatMap { try? JSONDecoder().decode(ThermostatState.self, from: $0) }
    }

    static func save(_ state: ThermostatState) {
        if let data = try? JSONEncoder().encode(state) { ActivityStore.defaults?.set(data, forKey: key) }
    }
}
