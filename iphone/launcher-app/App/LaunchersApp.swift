import SwiftUI
import UIKit
import WidgetKit

/// Whether the app was opened only to pass a widget tap on to another app.
/// While it is, the app draws nothing but black, matching the launch screen.
final class Hop: ObservableObject {
    static let shared = Hop()
    @Published var active = false
}

@main
struct LaunchersApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @StateObject private var hop = Hop.shared

    var body: some Scene {
        WindowGroup {
            Group {
                if hop.active { Color.black.ignoresSafeArea() } else { LauncherList() }
            }
            .preferredColorScheme(.dark)
        }
    }
}

final class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        HealthSync.shared.startObserving()  // Health may launch the app in the background for a new workout
        return true
    }

    func application(_ application: UIApplication, configurationForConnecting session: UISceneSession,
                     options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        let configuration = UISceneConfiguration(name: nil, sessionRole: session.role)
        configuration.delegateClass = SceneDelegate.self
        return configuration
    }
}

/// Opens widget links as early as UIKit delivers them: at launch, before SwiftUI draws,
/// or when the app is already running.
final class SceneDelegate: NSObject, UIWindowSceneDelegate {
    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        hop(options.urlContexts)
    }

    func scene(_ scene: UIScene, openURLContexts contexts: Set<UIOpenURLContext>) {
        hop(contexts)
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        Task { await HealthSync.shared.refresh() }
    }

    func sceneDidEnterBackground(_ scene: UIScene) {
        Hop.shared.active = false  // show the list next time the app is opened directly
    }

    private func hop(_ contexts: Set<UIOpenURLContext>) {
        guard let url = contexts.first?.url, url.scheme == "dotfiles-launchers" else { return }
        if url == Launchers.weightHealthLink {
            openWeightInHealth()
            return
        }
        let target: URL?
        switch url.host {
        case "open": target = Launchers.url(for: url.lastPathComponent)
        case "dashboard": target = Launchers.dashboardURL(for: url.lastPathComponent)
        default: target = nil
        }
        guard let target else { return }
        Hop.shared.active = true
        UIApplication.shared.open(target)
    }

    private func openWeightInHealth() {
        let weight = URL(string: "x-apple-health://SampleType/HKQuantityTypeIdentifierBodyMass")!
        let health = URL(string: "x-apple-health://")!
        Hop.shared.active = true
        Task { @MainActor in
            if await UIApplication.shared.open(weight) { return }
            if await UIApplication.shared.open(health) { return }
            Hop.shared.active = false
        }
    }
}

struct LauncherList: View {
    @Environment(\.openURL) private var openURL
    private let launchers = Launchers.load()

    var body: some View {
        // Lists every launcher, greyed out with ✗ when iOS says its URL can't be opened.
        ScrollView {
            VStack(alignment: .leading, spacing: 22) {
                ForEach(launchers) { launcher in
                    let url = URL(string: launcher.url)
                    let ok = url.map { UIApplication.shared.canOpenURL($0) } ?? false
                    Button {
                        if let url { openURL(url) }
                    } label: {
                        HStack(alignment: .firstTextBaseline) {
                            Text(launcher.text).font(.launcher(size: 30))
                            if !ok { Text("✗ \(launcher.url)").font(.launcher(size: 13)) }
                        }
                    }
                    .foregroundStyle(ok ? .white : .gray)
                }
                HomeAssistantSettings().padding(.top, 20)
                FocusStatus()
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .padding(32)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(.black)
        .task { await HealthSync.shared.requestAccess() }
    }
}

/// Paste a Home Assistant long-lived access token for its widgets. It goes to the Keychain only.
struct HomeAssistantSettings: View {
    @State private var token = ""
    @State private var status = "checking…"
    @State private var weightSyncStatus: String?
    @State private var syncingWeight = false

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("HOME ASSISTANT")
                .font(.launcher(size: 12)).tracking(2.5)
                .foregroundStyle(.white.opacity(0.45))
            HStack {
                SecureField("paste long-lived token", text: $token)
                    .font(.launcher(size: 15))
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                Button("save") { save() }
                    .font(.launcher(size: 15))
                    .disabled(token.isEmpty)
            }
            Text(status).font(.launcher(size: 13)).foregroundStyle(.white.opacity(0.6))
            if HomeAssistantConfig.load()?.weighIn != nil {
                Button("Sync latest weight to Apple Health") {
                    syncingWeight = true
                    Task {
                        defer { syncingWeight = false }
                        do {
                            try await WeightHealthSync.shared.requestAccess()
                            try await WeightHealthSync.shared.saveLatest()
                            weightSyncStatus = "Latest weigh-in synced"
                        } catch {
                            weightSyncStatus = error.localizedDescription
                        }
                    }
                }
                .font(.launcher(size: 15))
                .disabled(syncingWeight)
                if let weightSyncStatus {
                    Text(weightSyncStatus).font(.launcher(size: 13)).foregroundStyle(.white.opacity(0.6))
                }
            }
        }
        .foregroundStyle(.white)
        .task { await check() }
    }

    private func save() {
        let status = HomeAssistantToken.save(token.trimmingCharacters(in: .whitespacesAndNewlines))
        token = ""
        if status != errSecSuccess {
            self.status = "couldn't save token (\(status))"
            return
        }
        WidgetCenter.shared.reloadTimelines(ofKind: "Thermostat")
        WidgetCenter.shared.reloadTimelines(ofKind: "WeighIn")
        Task { await check() }
    }

    private func check() async {
        do {
            let state = try await HomeAssistant().thermostat()
            status = "connected · " + (state.current.map { "\(ThermostatLine.degrees($0))° inside" } ?? state.mode)
        } catch {
            status = error.localizedDescription
        }
    }
}

enum ThermostatLine {
    static func degrees(_ value: Double) -> String {
        value.rounded() == value ? String(Int(value)) : String(format: "%.1f", value)
    }
}
