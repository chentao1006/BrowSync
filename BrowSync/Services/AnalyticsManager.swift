import Foundation
import Aptabase

@MainActor
final class AnalyticsManager {
    static let shared = AnalyticsManager()
    private static let lastDailyHeartbeatDateKey = "lastDailyHeartbeatDate"
    private var isInitialized = false
    private var dailyHeartbeatTimer: Timer?
    
    private init() {}
    
    func initialize() {
#if !DEBUG && !LOCAL_PRO_TEST
        guard !isInitialized,
              let appKey = Bundle.main.object(forInfoDictionaryKey: "AptabaseAppKey") as? String,
              !appKey.isEmpty,
              let host = Bundle.main.object(forInfoDictionaryKey: "AptabaseHost") as? String,
              !host.isEmpty else { return }

        Aptabase.shared.initialize(appKey: appKey, with: InitOptions(host: host))
        isInitialized = true

        let settings = AppState.shared.settingsService.general
        if settings.analyticsEnabled {
            trackEvent("App Started")
        }

        scheduleDailyHeartbeat()
#endif
    }
    
    /// Accept only compile-time names. Existing menu analytics retains its
    /// historical action/browser dimensions; unknown browser IDs become Other.
    /// Never pass browsing content, custom app identifiers, or errors.
    func trackEvent(_ eventName: StaticString, props: [String: String]? = nil) {
        guard isInitialized, AppState.shared.settingsService.general.analyticsEnabled else { return }
        let name = eventName.description
        if name == "Menu Action", let action = props?["action"],
           ["Sync All", "Sync Bookmarks", "Sync State", "Open Browser"].contains(action) {
            var aptabaseProps: [String: Value] = ["action": action]
            if action == "Open Browser", let browser = props?["browser"] {
                let known = ["safari", "chrome", "arc", "edge", "brave", "firefox", "librewolf",
                             "vivaldi", "opera", "yandex", "orion", "helium", "browseros"]
                aptabaseProps["browser"] = known.contains(browser) ? browser : "other"
            }
            Aptabase.shared.trackEvent(name, with: aptabaseProps)
        } else {
            Aptabase.shared.trackEvent(name)
        }

        // The SDK normally flushes on its active-state timer, but menu-bar apps
        // can initialize after that notification has already fired.
        Aptabase.shared.flush()
    }

    /// Sends the lightweight daily liveness event only with usage analytics consent.
    private func scheduleDailyHeartbeat() {
        dailyHeartbeatTimer?.invalidate()

        let calendar = Calendar.autoupdatingCurrent
        let now = Date()
        guard let nextMidnight = calendar.nextDate(
            after: now,
            matching: DateComponents(hour: 0, minute: 0, second: 0),
            matchingPolicy: .nextTime
        ) else {
            return
        }

        dailyHeartbeatTimer = Timer(fire: nextMidnight, interval: 0, repeats: false) { [weak self] _ in
            Task { @MainActor [weak self] in
                self?.sendDailyHeartbeat()
            }
        }
        RunLoop.main.add(dailyHeartbeatTimer!, forMode: .common)
    }

    private func sendDailyHeartbeat() {
        let calendar = Calendar.autoupdatingCurrent
        let today = calendar.startOfDay(for: Date())
        let lastHeartbeat = UserDefaults.standard.object(forKey: Self.lastDailyHeartbeatDateKey) as? Date

        if lastHeartbeat.map({ calendar.isDate($0, inSameDayAs: today) }) != true,
           isInitialized, AppState.shared.settingsService.general.analyticsEnabled {
            trackEvent("Daily Heartbeat")
            UserDefaults.standard.set(today, forKey: Self.lastDailyHeartbeatDateKey)
        }

        scheduleDailyHeartbeat()
    }
}
