import AppIntents
import SwiftUI
import WidgetKit

@main
struct LaunchersWidgets: WidgetBundle {
    var body: some Widget {
        LauncherWidget()
        ActivityWidget()
        SpinsWidget()
        ThermostatWidget()
        WeighInWidget()
        MailControl()
    }
}

enum LauncherPage: String, AppEnum {
    case all, personal, work, focus

    static var typeDisplayRepresentation: TypeDisplayRepresentation = "Page"
    static var caseDisplayRepresentations: [LauncherPage: DisplayRepresentation] = [
        .all: "All", .personal: "Personal", .work: "Work", .focus: "Follow Focus",
    ]

    /// Follow Focus becomes the page the active Focus filter names, or the last one saved.
    func resolved() async -> LauncherPage {
        guard self == .focus else { return self }
        let page = (try? await LaunchersFocusFilter.current)?.page ?? FocusPage.current
        return page == .work ? .work : .personal
    }
}

/// Which part of a page's list a widget shows. A Large widget (4 icon rows) stacked on a Medium one
/// (2 icon rows) fills a Home Screen page, so the top part takes two thirds of the list.
enum LauncherSection: String, AppEnum {
    case whole, top, bottom

    static var typeDisplayRepresentation: TypeDisplayRepresentation = "Part"
    static var caseDisplayRepresentations: [LauncherSection: DisplayRepresentation] = [
        .whole: "Whole list", .top: "Top (Large)", .bottom: "Bottom (Medium)",
    ]

    func slice(_ launchers: [Launcher]) -> [Launcher] {
        let split = Int((Double(launchers.count) * 2 / 3).rounded(.up))
        return switch self {
        case .whole: launchers
        case .top: Array(launchers.prefix(split))
        case .bottom: Array(launchers.dropFirst(split))
        }
    }
}

/// The "Edit Widget" options: which page's launchers this widget shows, and which part of them.
struct LauncherWidgetIntent: WidgetConfigurationIntent {
    static var title: LocalizedStringResource = "Launchers"
    static var description = IntentDescription("Choose which launchers to show.")

    @Parameter(title: "Page", default: .all) var page: LauncherPage
    @Parameter(title: "Part", default: .whole) var section: LauncherSection
}

struct LauncherEntry: TimelineEntry {
    let date: Date
    let launchers: [Launcher]
    /// A dimmed page name above the list; none when the widget continues a list from above.
    var heading: String? = nil
}

struct LauncherProvider: AppIntentTimelineProvider {
    func placeholder(in context: Context) -> LauncherEntry { entry(.all, .whole) }
    func snapshot(for configuration: LauncherWidgetIntent, in context: Context) async -> LauncherEntry {
        entry(await configuration.page.resolved(), configuration.section)
    }
    func timeline(for configuration: LauncherWidgetIntent, in context: Context) async -> Timeline<LauncherEntry> {
        // Contents change with a new build, or when the Focus filter reloads the widget.
        Timeline(entries: [entry(await configuration.page.resolved(), configuration.section)], policy: .never)
    }
    private func entry(_ page: LauncherPage, _ section: LauncherSection) -> LauncherEntry {
        let launchers = Launchers.load().filter { page == .all || $0.page == page.rawValue }
        let heading = page == .all || section == .bottom ? nil : page.rawValue.uppercased()
        return LauncherEntry(date: .now, launchers: section.slice(launchers), heading: heading)
    }
}

/// Widgets can only open their own app, so each row links into Launchers, which opens the target app.
/// The kind stays "LauncherLink" so widgets already on the Home Screen keep working.
struct LauncherWidget: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind: "LauncherLink", intent: LauncherWidgetIntent.self,
                               provider: LauncherProvider()) { entry in
            LauncherGrid(launchers: entry.launchers, heading: entry.heading)
                .containerBackground(.black, for: .widget)
        }
        .configurationDisplayName("Launchers")
        .description("Text launchers for your apps. Edit the widget to pick a page.")
        .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
    }
}

/// A quiet list: an optional dimmed heading, then evenly spaced rows that fill the widget.
/// Fills columns top to bottom; shows only what fits, since widgets can't scroll.
struct LauncherGrid: View {
    @Environment(\.widgetFamily) private var family
    let launchers: [Launcher]
    var heading: String? = nil

    /// One column when the launchers fit, so a page's list reads top to bottom; two when they don't.
    private var layout: (columns: Int, rows: Int) {
        let (maxColumns, maxRows) = switch family {
        case .systemSmall: (1, 4)
        case .systemMedium: (2, 4)
        default: (2, heading == nil ? 12 : 11)
        }
        let columns = min(maxColumns, max(1, Int((Double(launchers.count) / Double(maxRows)).rounded(.up))))
        // Every column gets the same rows, so rows line up across columns.
        let rows = min(maxRows, Int((Double(launchers.count) / Double(columns)).rounded(.up)))
        return (columns, max(rows, 1))
    }

    private var size: CGFloat {
        switch (family, layout.columns) {
        case (.systemSmall, _): 18
        case (_, 1): 24
        default: 19
        }
    }

    var body: some View {
        let (columns, rows) = layout
        let shown = Array(launchers.prefix(columns * rows))
        VStack(alignment: .leading, spacing: 6) {
            if let heading {
                Text(heading)
                    .font(.launcher(size: 12))
                    .tracking(2.5)
                    .foregroundStyle(.white.opacity(0.45))
                    .widgetAccentable()
            }
            HStack(alignment: .top, spacing: 16) {
                ForEach(0..<columns, id: \.self) { column in
                    VStack(alignment: .leading, spacing: 0) {
                        let slice = Array(shown.dropFirst(column * rows).prefix(rows))
                        ForEach(slice) { launcher in
                            Link(destination: Launchers.appLink(for: launcher.id)) {
                                Text(launcher.text)
                                    .font(.launcher(size: size))
                                    .foregroundStyle(.white)
                                    .lineLimit(1)
                                    .minimumScaleFactor(0.7)
                                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
                                    .contentShape(Rectangle())
                            }
                        }
                        // Empty rows keep a short column's spacing the same as a full one.
                        ForEach(slice.count..<rows, id: \.self) { _ in
                            Color.clear.frame(maxHeight: .infinity)
                        }
                    }
                }
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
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
