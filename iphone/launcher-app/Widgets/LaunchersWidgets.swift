import AppIntents
import SwiftUI
import WidgetKit

@main
struct LaunchersWidgets: WidgetBundle {
    var body: some Widget {
        LauncherWidget()
        MailControl()
    }
}

struct LauncherEntry: TimelineEntry {
    let date: Date
    let launchers: [Launcher]
}

struct LauncherProvider: TimelineProvider {
    func placeholder(in context: Context) -> LauncherEntry { entry() }
    func getSnapshot(in context: Context, completion: @escaping (LauncherEntry) -> Void) { completion(entry()) }
    func getTimeline(in context: Context, completion: @escaping (Timeline<LauncherEntry>) -> Void) {
        completion(Timeline(entries: [entry()], policy: .never))  // contents only change with a new build
    }
    private func entry() -> LauncherEntry { LauncherEntry(date: .now, launchers: Launchers.load()) }
}

/// Widgets can only open their own app, so each row links into Launchers, which opens the target app.
/// The kind stays "LauncherLink" so widgets already on the Home Screen keep working.
struct LauncherWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "LauncherLink", provider: LauncherProvider()) { entry in
            VStack(alignment: .leading, spacing: 10) {
                ForEach(entry.launchers) { launcher in
                    Link(destination: Launchers.appLink(for: launcher.id)) {
                        Text(launcher.text)
                            .font(.launcher(size: 22))
                            .foregroundStyle(.white)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .contentShape(Rectangle())
                    }
                }
                Spacer(minLength: 0)
            }
            .containerBackground(.black, for: .widget)
        }
        .configurationDisplayName("Launchers")
        .description("Text launchers for your apps.")
        .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
    }
}

/// A Control Center button that opens mail through the same Launchers link.
struct MailControl: ControlWidget {
    var body: some ControlWidgetConfiguration {
        StaticControlConfiguration(kind: "LauncherMail") {
            ControlWidgetButton(action: OpenURLIntent(Launchers.appLink(for: "mail"))) {
                Label("mail", systemImage: "envelope")
            }
        }
        .displayName("Mail")
    }
}
