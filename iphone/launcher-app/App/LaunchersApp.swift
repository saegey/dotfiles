import SwiftUI
import UIKit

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
        guard let url = contexts.first?.url, url.scheme == "dotfiles-launchers", url.host == "open",
              let target = Launchers.url(for: url.lastPathComponent) else { return }
        Hop.shared.active = true
        UIApplication.shared.open(target)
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
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .padding(32)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(.black)
        .task { await HealthSync.shared.requestAccess() }
    }
}
