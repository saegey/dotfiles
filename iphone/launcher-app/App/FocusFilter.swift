import AppIntents
import SwiftUI
import WidgetKit

/// What the app knows about the Focus: the saved page, when the filter last ran, and the filter iOS
/// reports as active now. Opening the app also catches up the widgets if a Focus change was missed.
struct FocusStatus: View {
    @State private var lines = ["checking…"]

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("FOCUS")
                .font(.launcher(size: 12)).tracking(2.5)
                .foregroundStyle(.white.opacity(0.45))
            ForEach(lines, id: \.self) { Text($0).font(.launcher(size: 13)) }
        }
        .foregroundStyle(.white.opacity(0.6))
        .task { await check() }
    }

    private func check() async {
        var lines = ["widgets show: \(FocusPage.current.rawValue)"]
        lines.append(FocusPage.lastRun.map {
            "filter last ran: \($0.formatted(date: .abbreviated, time: .standard))"
        } ?? "filter hasn't run")
        do {
            let active = try await LaunchersFocusFilter.current
            lines.append("iOS filter now: \(active.page.rawValue)")
            if active.page != FocusPage.current {
                FocusPage.current = active.page
                WidgetCenter.shared.reloadTimelines(ofKind: "LauncherLink")
                lines.append("caught up widgets to \(active.page.rawValue)")
            }
        } catch {
            lines.append("iOS filter now: none (\(error.localizedDescription))")
        }
        self.lines = lines
    }
}
