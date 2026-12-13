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
        VStack(alignment: .leading, spacing: 28) {
            ForEach(launchers) { launcher in
                Button(launcher.text) {
                    if let url = URL(string: launcher.url) { openURL(url) }
                }
                .font(.launcher(size: 34))
                .foregroundStyle(.white)
            }
            Spacer()
        }
        .padding(32)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(.black)
    }
}
