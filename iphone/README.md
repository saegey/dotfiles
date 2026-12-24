# iPhone setup

`layout.json` is the proposed app layout in Apple Configurator format. The first array is the Dock, followed by Personal and Work in that order. `setup.yaml` records the intended Focus associations and where new apps should go. The `baseline/` directory holds the original device exports and is ignored by Git.

## Setup script

`scripts/setup-iphone` uses Apple Configurator's `cfgutil` to apply this folder to one USB-connected, unlocked iPhone. Commands that change the phone only preview unless you add `--apply`.

| Command | What it does |
| --- | --- |
| `status` | Shows the device name, iOS version, supervision and the App Store app count |
| `capture` | Saves the live layout, apps and profiles to `baseline/captures/<timestamp>/` |
| `layout [--apply]` | Applies the Dock and pages from `layout.json`. Every other app goes into alphabetical folders on the last page. Apps that aren't installed or are listed in `apps.json` are skipped. After applying, it reads the layout back and saves the previous one |
| `profiles [--apply] [--only NAME…]` | Builds profiles from `profiles/certs/`, `launchers.json` and `fonts.json`, adds any `profiles/*.mobileconfig`, and sends the ones that are missing or changed |
| `prune [--apply]` | Removes the installed apps listed under `remove` in `apps.json`. This deletes their data |
| `verify` | Compares the phone with this setup and prints the steps that must be done on the phone |

Web apps that were removed from the Home Screen stay installed, but `layout` doesn't put them back. Run the tests with `python3 -m unittest scripts/tests/test_setup_iphone.py`.

## Profiles

`profiles/certs/*.pem` holds public root certificates for local HTTPS. Each one becomes a root certificate profile with the identifier `dotfiles.iphone.cert.<file name>`, and its UUIDs come from the certificate fingerprint, so rebuilding gives the same profile. An unsupervised iPhone refuses profiles sent over USB, so on one, `profiles --apply` copies them to **iCloud Drive → iPhone Profiles** instead. On the iPhone, open each file from Files, install it in **Settings → General → VPN & Device Management**, and for root certificates turn on full trust in **Settings → General → About → Certificate Trust Settings**. On a supervised iPhone the script installs profiles directly.

`launchers.json` lists text launchers for the Launchers app (below). Those marked `"webclip": true` also become web clips in a single "Launchers" profile, with its own label, URL (usually an app's URL scheme, such as `googlegmail://`), and an icon showing its `text`. The icons use the font selected in `fonts/monospace.json` and are rendered by `scripts/setup-iphone-render.swift`. Every icon uses the same font size, fitted to the longest text.

`fonts.json` lists the faces of the selected monospace font to install. These fonts are available to apps that let you choose one, such as Pages and some editors. They don't change the system font or the labels under icons.

The phone reports only each profile's identifier, so the script keeps a hash of what it last sent in `~/.local/state/dotfiles/iphone-profiles.json`. A profile whose content changed is sent again. Use `--only launchers fonts` to limit which profiles are sent, by file name.

A certificate already installed by hand under the same name is reported and left alone. To switch it to the managed copy, remove the old profile in Settings and run `profiles --apply` again. The `mkcert root@fd88f37cd4c4` profile on the phone has no certificate in this folder yet. Add its `rootCA.pem` (from `mkcert -CAROOT` in the environment that created it) to `profiles/certs/` to manage it here.

Per-app notification settings need the `com.apple.notificationsettings` payload, which only works on a supervised iPhone. Supervising requires erasing the phone with `cfgutil prepare --supervise`.

## Capture the baseline

The read-only USB capture in `baseline/` includes `apps.csv` (the app inventory), `apps.xcode.json` (the original Xcode export), `layout.springboard.json` (the raw Home Screen snapshot), `profiles.json` (installed configuration profile metadata), and `device.json` (the iPhone model and iOS version). The SpringBoard snapshot is a reference for rebuilding the layout. Use a separate export from `cfgutil` to get its apply format.

`baseline/layout.json` is the Configurator export. On the iPhone 16 Pro running iOS 27.0.1, it returned three pages, the confirmed empty Dock, and six folder entries with no app IDs inside them. The SpringBoard snapshot shows four widget or stack entries that the Configurator export omits. The export serves as a partial inventory of the old layout.

For app pruning, use `baseline/app-review.csv`. It combines the inventory with reported app and data sizes and the placement visible in the Home Screen export. Fill in the Decision and Notes columns as you review. A blank size means the device did not report a measurement. The raw readings are in `storage.json` and `app-sizes.json`. The device reports multiple availability counters, so use Settings → General → iPhone Storage for the user-facing free-space figure and category breakdown.

## Export a layout for Configurator

Install [Apple Configurator](https://apps.apple.com/us/app/apple-configurator/id1037126344), connect and unlock the iPhone, and tap Trust if prompted. Quit the Configurator window before using its bundled CLI. Run these commands from the repository root with one iPhone connected.

```sh
cfgutil='/Applications/Apple Configurator.app/Contents/MacOS/cfgutil'
mkdir -p iphone/baseline
"$cfgutil" get-icon-layout > iphone/baseline/layout.json
```

Check that each export completed successfully before using it. Record the iOS version and capture Home Screen screenshots so widget placement and hidden pages can be checked separately. Record the current Focus page and Lock Screen associations in Settings → Focus and the trigger and action for each enabled automation in Shortcuts → Automation. If configuration profiles matter, record their display names in Settings → General → VPN & Device Management. Keep these notes and screenshots with the baseline.

After applying a proposed layout, read it back and compare app positions with `layout.json`. Configurator can have trouble reading layouts with widgets, and iOS may reflow pages when applying an icon layout.

## Link launchers to Focus

Launcher widgets follow the Focus, so one Home Screen page serves both. Edit each launcher widget and set **Page** to **Follow Focus**. Then, on the iPhone, open **Settings → Focus → Work → Focus Filters → Add Filter → Launchers** and choose **Work**; do the same under the Personal Focus with **Personal**. When the Focus changes, iOS redraws the widgets, and each one asks iOS which page the active Launchers Focus filter names. iOS does not reliably run the filter itself in the app, so the widgets do not rely on it. With no Focus on, they show Personal. Opening Launchers shows the page, when the filter last ran, and the filter iOS reports as active. iOS can't set Focus filters from code, so `setup.yaml` records the choices.

On the iPhone, open **Settings → Focus → Personal → Options** and turn off **Dim Lock Screen** so the wallpaper stays visible in Personal Focus. To check it, turn on Personal Focus, then lock and wake the phone. The wallpaper should be visible with **Personal** still shown at the bottom of the Lock Screen.

Under **Settings → Focus → Work → Customize Screens**, leave the Lock Screen unlinked. If a preview is assigned, tap the minus on the left preview to unlink it. Selecting a linked Lock Screen activates its Focus, including outside the configured schedule. Under **Set a Schedule**, enable **9:00 a.m.–5:00 p.m., Monday–Friday**. Enable **Share Across Devices** in Focus settings and verify that the same Work schedule appears in **System Settings → Focus → Work** on the Mac mini and work MacBook signed in to the same Apple Account. `scripts/setup-iphone verify` prints these manual checks. [Apple’s Lock Screen and Focus guide](https://support.apple.com/guide/iphone/create-a-custom-iphone-lock-screen-iph4d0e6c351/ios)

On this iPhone, applying only the Dock and the two main pages caused iOS to append the remaining icons to Work and add pages. The applied file is `baseline/layout.with-other-apps.json`. It keeps the Dock and the first two pages from `layout.json` and puts the other icons into folders on page three. `baseline/layout.applied.json` is the device readback. Configurator may report `/` for a blank slot.

## Dome wallpaper

The local `wallpapers/Dome-light.jpg` and `wallpapers/Dome-dark.jpg` files contain the two images from Apple's macOS Dome wallpaper. The JPEGs are ignored by Git. Put both files in **Files → iCloud Drive → Shortcuts → Dome** under their existing names. Create a Photos wallpaper pair on the iPhone using either image.

Open `shortcuts/Dome Light.shortcut` and `shortcuts/Dome Dark.shortcut` from Files on the iPhone. Choose the same photo wallpaper pair during both imports. Run each once to check that the image and Appearance change and to handle permission prompts. In each shortcut's editor on iPhone, add a Time of Day trigger, choose Sunrise for Dome Light or Sunset for Dome Dark, and enable the automation. For a manual switch, run either shortcut from the Home Screen or Action Button.

`setup.yaml` records the schedules. To rebuild the shortcut files, run `python3 iphone/shortcuts/build-dome.py <output-directory>` and sign each generated file with `shortcuts sign --mode anyone --input <unsigned-file> --output <signed-file>` on the Mac.

Both shortcuts must update the same Photos wallpaper. The Set Wallpaper step changes the photo inside one chosen wallpaper but doesn't switch to it, so a shortcut set to a hidden wallpaper appears to do nothing. To build a shortcut that targets a known wallpaper, without asking on import, pass `--poster <UUID>[:<name>]`. Get the UUID from a synced shortcut, or from `cfgutil syslog` while running one: it appears in PosterBoard's `CreateAFacePhotos(<UUID>)` lines, and `currentActivePosterForRole` names the one on screen. Poster UUIDs differ on each device.

## Launchers app

`launcher-app/` is a small iOS app with a text-launcher widget and a Control Center control. Like the web clips, it reads `launchers.json`. A widget can only open its own app, so each widget row opens Launchers with `dotfiles-launchers://open/<id>`, and Launchers immediately opens the launcher's URL. A black launch screen keeps the hop to a brief black blink. Opening a third-party app this way asks for permission once, instead of on every tap as web clips do.

The **GrooveNet Web** row runs a shortcut named **GrooveNet Web Test**. Create it in Shortcuts with one **Open URLs** action set to `webapp://groovenet.home.arpa/` and keep the original GrooveNet web app installed from Safari. Run the shortcut directly on the iPhone to check that it opens GrooveNet before testing the launcher.

`project.yml` is the XcodeGen spec; the generated `Launchers.xcodeproj` is ignored by Git. Signing values go in `Config/Signing.xcconfig`, which is also ignored by Git (copy `Config/Signing.xcconfig.example`). Xcode needs the Apple ID for that team in **Settings → Accounts**. To build and install on the connected iPhone, run `iphone/launcher-app/install`. Builds signed by a free Personal Team expire after 7 days.

The **Activity** widget shows running and cycling miles for this week and month, plus the last workout, from Apple Health. Widgets can't read Health reliably, so the app reads the last two months of running and cycling workouts and saves them to an App Group (`group.<app bundle ID>`) for the widget. It reads when it opens, including when a launcher hops through it, and when Health wakes it in the background after a new workout. Weeks run Monday to Sunday. The widget totals the saved workouts when it draws and redraws each midnight, so the week and month roll over on time. A workout saved by several apps (Garmin Connect, Strava, the Watch) overlaps in time, and only the longest copy counts. Open Launchers once to allow Health access. Health data is locked while the phone is locked, so totals update after the next unlock.

The **Spins** widget shows this month's GrooveNet spins next to last month's whole-month total, plus hours, records pulled and records new to rotation. It reads `GET /api/spins/recap` from the server in `iphone/dashboard.json` every 30 minutes. That server must be reachable from the phone, at home or over Tailscale, with its Caddy certificate trusted. When it can't be reached, the widget shows the last numbers it saved and marks them offline. Tapping it opens the `link` in `dashboard.json`, `groovenet://spins`, through the Launchers app.

The **Thermostat** widget shows the Home Assistant thermostat named in `dashboard.json`: the temperature inside, the target, whether it's heating, and the preset. Its **−** and **+** buttons move the target by one thermostat step, and the Medium size has a button for each preset. The buttons call the Home Assistant REST API from the widget, without opening an app. Create a long-lived access token in Home Assistant (profile → Security) and paste it into the Launchers app. It's stored in the Keychain under the App Group, so the widget can read it, and never in the repo. The widget refreshes every 15 minutes and right after a button tap. When Home Assistant can't be reached, it shows the last reading and marks it offline.

The **Weigh-In** Home Screen widget uses the same Home Assistant token. Set the weight and last weigh-in entities under `home_assistant.weigh_in` in `dashboard.json`. For kilogram readings, it shows the equivalent in pounds in large type and the original kilograms below. It also shows the timestamp of the last weigh-in in your local time. Add **Launchers → Weigh-In** from the widget gallery in Small or Medium size. Tapping the widget opens Apple Health’s Weight page when iOS recognizes the link.

In Launchers, tap **Sync latest weight to Apple Health** and give the app permission to write Weight. The sync uses the scale’s measurement time and saves one entry per weigh-in. To run it on a schedule, use **Sync Latest Weigh-In** in a time-of-day automation in Shortcuts after granting permission in Launchers.
