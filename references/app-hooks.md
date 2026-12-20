# A screenshot mode in the app

The workflows open the app on one screen at a time with sample data. The app needs a small hook for that, active only
in debug builds. Keep it to reading arguments and choosing what to show: no test-only screens.

## iOS (SwiftUI)

```swift
enum Shots {
    // xcrun simctl launch <id> <bundle> -shots YES -shotsScreen settings
    static let on: Bool = {
        #if DEBUG
        return UserDefaults.standard.bool(forKey: "shots")
        #else
        return false
        #endif
    }()
    static let screen = on ? UserDefaults.standard.string(forKey: "shotsScreen") : nil
}
```

Launch arguments of the form `-key value` land in `UserDefaults`, so nothing else is needed. At startup, if `Shots.on`,
load the bundled sample data into a temporary folder and open `Shots.screen`.

## Android (Kotlin)

```kotlin
object Shots {
    // adb shell am start -n app.example/.MainActivity --ez shots true --es shotsScreen settings
    var on = false; private set
    var screen: String? = null; private set
    fun read(a: Activity) {
        if (a.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE == 0) return
        on = a.intent.getBooleanExtra("shots", false)
        screen = if (on) a.intent.getStringExtra("shotsScreen") else null
    }
}
```

Call `Shots.read(this)` in `onCreate` before `setContent`. In shots mode, skip onboarding, permission prompts and
"what's new" sheets, since any dialog covers the picture.

## Web

A route per screen is usually enough (`/#/settings`). If the app needs a signed-in user, have the screenshot script
start the server with a throwaway account and sample data, as `templates/web/web-shots.mjs` shows.

## Sample data

- Made up, bundled with the app or the test tools, never copied from a real account.
- Rich enough that every screen looks used: a few items with real-looking names, one long title, one empty state.
- Fixed dates ("Dec 1") rather than "now", so pictures do not change every day.
