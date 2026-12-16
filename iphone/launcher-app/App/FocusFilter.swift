import AppIntents
import WidgetKit

/// Settings → Focus → [Focus] → Focus Filters → Launchers: the page launcher widgets show in that Focus.
/// iOS runs this when the Focus turns on, and again with the default (Personal) when it turns off.
struct LaunchersFocusFilter: SetFocusFilterIntent {
    static var title: LocalizedStringResource = "Launchers page"
    static var description: IntentDescription? = IntentDescription(
        "Launcher widgets set to Follow Focus show this page.")

    @Parameter(title: "Page", default: .personal) var page: FocusPage

    var displayRepresentation: DisplayRepresentation {
        DisplayRepresentation(title: "\(page.rawValue.capitalized) launchers")
    }

    func perform() async throws -> some IntentResult {
        FocusPage.current = page
        WidgetCenter.shared.reloadTimelines(ofKind: "LauncherLink")
        return .result()
    }
}
