import SwiftUI
import UIKit

/// One entry from iphone/launchers.json, which is bundled into the app and the widget extension.
struct Launcher: Codable, Identifiable, Hashable {
    let id: String
    let text: String
    let label: String
    let url: String
    let page: String?
}

enum Launchers {
    private struct File: Codable { let launchers: [Launcher] }

    static func load() -> [Launcher] {
        guard let url = Bundle.main.url(forResource: "launchers", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let file = try? JSONDecoder().decode(File.self, from: data)
        else { return [] }
        return file.launchers
    }

    static func url(for id: String) -> URL? {
        load().first { $0.id == id }.flatMap { URL(string: $0.url) }
    }

    /// Widgets can only open their own app, so a launcher link opens this app, which opens the target.
    static func appLink(for id: String) -> URL {
        URL(string: "dotfiles-launchers://open/\(id)")!
    }
}

/// The monospace font installed by the fonts profile, or the system monospace font without it.
extension Font {
    static func launcher(size: CGFloat) -> Font {
        UIFont(name: "MapleMono-NF-SemiBold", size: size) != nil
            ? .custom("MapleMono-NF-SemiBold", fixedSize: size)
            : .system(size: size, weight: .semibold, design: .monospaced)
    }
}
