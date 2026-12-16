import AppIntents
import Foundation
import WidgetKit

/// The launcher page for the current Focus. The app's Focus filter saves it when a Focus turns on
/// or off, and launcher widgets set to "Follow Focus" read it. Shared through the App Group.
enum FocusPage: String, AppEnum {
    case personal, work

    static var typeDisplayRepresentation: TypeDisplayRepresentation = "Page"
    static var caseDisplayRepresentations: [FocusPage: DisplayRepresentation] = [
        .personal: "Personal", .work: "Work",
    ]

    private static let key = "focus.page.v1"
    private static var defaults: UserDefaults? {
        (Bundle.main.object(forInfoDictionaryKey: "AppGroup") as? String).flatMap(UserDefaults.init(suiteName:))
    }

    /// When iOS last ran the Focus filter, shown in the app to check that Focus changes arrive.
    static var lastRun: Date? {
        get { defaults?.object(forKey: "focus.ran.v1") as? Date }
        set { defaults?.set(newValue, forKey: "focus.ran.v1") }
    }

    /// Personal until a Focus filter says otherwise.
    static var current: FocusPage {
        get { defaults?.string(forKey: key).flatMap(FocusPage.init(rawValue:)) ?? .personal }
        set { defaults?.set(newValue.rawValue, forKey: key) }
    }
}

/// Settings → Focus → [Focus] → Focus Filters → Launchers: the page launcher widgets show in that Focus.
/// iOS doesn't reliably run perform() when the Focus changes, so launcher widgets ask for `current`
/// themselves when they draw; perform() and opening the app also save the page for later.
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
        FocusPage.lastRun = .now
        WidgetCenter.shared.reloadTimelines(ofKind: "LauncherLink")
        return .result()
    }
}
