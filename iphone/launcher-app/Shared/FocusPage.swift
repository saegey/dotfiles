import AppIntents
import Foundation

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

    /// Personal until a Focus filter says otherwise.
    static var current: FocusPage {
        get { defaults?.string(forKey: key).flatMap(FocusPage.init(rawValue:)) ?? .personal }
        set { defaults?.set(newValue.rawValue, forKey: key) }
    }
}
