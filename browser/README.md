# Browser appearance

## Vimium C tab-switcher trial

```sh
./scripts/setup-vimium-c --install-host
```

Requires Git, Node.js, npm, and network access. Builds
[Vimium C](https://github.com/gdh1995/vimium-c) 2.13.3 at commit
`719036af2cdc6eddd81465343af6e2690a0272eb` as a Chrome Manifest V3 extension.
The upstream shrinkwrap pins dependencies. The script redirects one obsolete
registry.nlark.com tarball URL to npmjs.org, retaining its version and integrity
hash, then restores the upstream file. Dependency install scripts are disabled;
the extension's own icon preparation runs explicitly. Sources, dependencies,
cache, build output, and generated settings stay in `browser/extensions/.local/`
(Git-ignored). This optional trial is not part of bootstrap. `--install-host`
registers a native-messaging host in the current Mac user's Chrome directory;
its paths are generated locally and are never committed. Run this command on
each Mac after cloning/syncing dotfiles. It uses the system Python 3 interpreter.

1. Open `chrome://extensions`, enable **Developer mode**, choose **Load unpacked**,
   and select `browser/extensions/.local/vimium-c/dist` in this checkout.
2. The extension connects to the native host and applies the tracked settings
   and CSS automatically. No Options import is needed. When upgrading from the
   earlier manual trial, click **Reload** once and accept any Chrome prompt for
   the new native-messaging permission.
3. Cmd-P is suggested automatically on fresh installs. If Chrome leaves a
   conflict or an older assignment, visit `chrome://extensions/shortcuts`, clear
   Cmd-P from QuicKey, and assign it to Vimium C's **User Customized 1** command.
   This browser-owned binding is separate from Vimium C settings.
4. Refresh an ordinary website tab and press **Cmd-P**. Type to search open tabs,
   use arrow keys and Enter to switch, or Escape to dismiss.

The profile disables default Vim key mappings (`unmapAll`), adds the tab picker
and its Chrome shortcut, and disables settings sync for this local trial.
The palette sits centered horizontally near the top of the page, caps its width
at 744px including its frame margins (720px of visible content), and shows up
to 25 matches with titles and URLs, limited by the available window height,
without previews. Scroll the mouse wheel/trackpad or press Page Up/Down to page
through additional tabs (Shift-Up/Down also works). Typing filters all open tabs.
The outer width and
centering are set in the `#ui` CSS section; `vomnibarOptions.sizes` alone does
not constrain the outer frame on modern Chrome.
Long titles and URLs truncate with an ellipsis. Results have an 8px inset and
shortcut numbers sit at the right edge of each row.
Chrome restricts extension overlays on internal pages and the Chrome Web Store;
start testing on a normal website.

Edit `browser/extensions/vimium-c.css` for fonts, layout, and appearance. The
`/* desktop-theme palette */` marker receives colors from the active
`desktop-theme` light/dark pair through the native host, without writing generated
colors into Git. Run `desktop-theme catppuccin`, `desktop-theme rose-pine`, or
`desktop-theme --terminal-preset solarized` to change the pair; editing the
selected palette JSON also updates the popup within about a second. The local
selection takes priority over the shared catalog defaults.

The trial enables **Auto switch between light and dark mode**. On macOS the
native bridge reads OS appearance directly in automatic mode, so a fixed Chrome
theme cannot pin the popup to one appearance. Manual Vimium C light/dark settings
still select the matching half of the pair. Without a configured pair, both
modes use the selected desktop palette.

Layout and font edits still sync both ways through Vimium C Options. Generated
palette declarations are replaced with the marker when saving back to the tracked
CSS; edit palette JSON to change colors, and keep the marker when editing Options.
The skin takes layout inspiration from this
[Spotlight-style theme](https://github.com/gdh1995/vimium-c/discussions/1440).
Keep CSS dimensions consistent with the
`vomnibarOptions.sizes` values in `browser/extensions/vimium-c.settings.json`.

### Moving changes between Macs

Commit/push the CSS and settings JSON from the Mac where you changed them, then
pull on the other Mac. Its running extension picks up the file changes without
an import or rebuild. The bridge does not run Git or push changes automatically.
Only the preferences already in the tracked template plus custom CSS are managed;
other Options, exclusions, browsing data, and machine-specific state stay local.
Google settings sync remains disabled to avoid a second source of truth.

For extension code/bridge updates, run `./scripts/setup-vimium-c`. Once the
bridge is enabled, a completed build automatically reloads the extension. The
host watches a completion marker, so intermediate build output cannot trigger
a reload. Existing web pages may need a refresh after an extension code update.
The stable manifest key preserves the extension ID across machines and checkouts.

The native host is `scripts/vimium-c-native-host`; its Chrome registration is
`~/Library/Application Support/Google/Chrome/NativeMessagingHosts/com.dotfiles.vimium_c.json`.
It connects only to this extension ID, uses no local network server, and watches
files while Chrome keeps its native port connected. Invalid config retains the
last applied browser settings. Writes are allowlisted, serialized, and atomic
per file. If a browser save races with changes already on disk, disk wins; retry
the Options edit after the new settings apply. Separate Chrome profiles sharing
this host also share the managed preferences. Changes made while disconnected
are replaced by the tracked files on reconnect; export them manually first if
you need to preserve them. Error details appear in the extension service worker
console. A failed connection retries each minute after the host is installed.

After moving the checkout, rerun `./scripts/setup-vimium-c --install-host` and
load its new folder in Chrome. Keep the output folder in place while loaded.
Remove Vimium C from Chrome to end the trial; the native host then stops with
the connection. Its Chrome registration can also be deleted. QuicKey and
TabKnight can stay disabled while comparing them.

## QuicKey extension trial

Build the optional [QuicKey](https://github.com/fwextensions/QuicKey) trial:

```sh
./scripts/setup-quickey
```

Requires Git, Node.js, npm, and network access. The script pins release 2.0.2
at commit `97639c2a433903e2612fcd8b6a5101c7b1157a2c` and uses `npm ci` with
the upstream lockfile. This older release avoids the author's local-file
dependency present in the newer 2.5.1 source. Dependency install scripts are
disabled. Downloads, dependencies, cache, and build output stay in the ignored
`browser/extensions/.local/` directory; this trial is not part of bootstrap.

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select this checkout's
   `browser/extensions/.local/quickey/build/out` directory.
3. Press **Ctrl-E** for the search popup, or **Ctrl-Q** for the recent-tab
   switcher on macOS. Configure bindings at `chrome://extensions/shortcuts`.

Keep the output folder in place while installed. Rerun the script to rebuild
the same version, then click **Reload** in Chrome. Options remain local to the
browser. To end the trial, remove QuicKey from `chrome://extensions`; its ignored
source and cache directories can then be deleted. TabKnight can remain installed
or be disabled while comparing the two.

### QuicKey skin and centered search

At `chrome://extensions/shortcuts`, assign **Cmd-P** to **Search in alt-tab-style
popup** (clear it from **Activate the extension** first). This opens a separate
window centered over Chrome, with search focused.

Edit `browser/extensions/quickey.css` to customize the skin. It starts with
Rosé Pine Dawn/Moon colors selected by macOS appearance and Maple Mono when
installed. Change the `--skin-*` variables for colors and font, or add CSS rules.
Run `./scripts/setup-quickey` and click **Reload** on QuicKey's extension card to
apply edits; close and reopen the popup afterward. The script appends the skin
after upstream CSS on each fresh build, without modifying the source checkout.
Keep popup dimensions and row heights unchanged because the virtual list uses
matching dimensions in JavaScript. Native window borders and title bars are
controlled by Chrome/macOS. This skin is independent of `desktop-theme` exports.

## TabKnight extension trial

Build the optional [TabKnight](https://github.com/AitorGallardo/tabknight) trial:

```sh
./scripts/setup-tabknight
```

The script requires Git, Node.js, npm, and network access. It downloads source
pinned to commit `8909b5ec8df620a64772faca1f195fad06691952` (version 0.34.3),
installs a local Bun 1.4.5 runtime, and builds with the upstream frozen lockfile.
Source, dependencies, runtime, and output stay in the Git-ignored
`browser/extensions/.local/` directory. This trial is not part of bootstrap.

In the Chrome profile where you want to try it:

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select this checkout's
   `browser/extensions/.local/tabknight/dist` directory.
3. Refresh existing website tabs, then press **Cmd-K** to open TabKnight.
   Check or change bindings at `chrome://extensions/shortcuts` if needed.

Keep that folder in place while installed. Rerunning the script rebuilds the
same pinned version; click **Reload** on the extension card afterward. To
upgrade deliberately, update the commit in the script, rebuild, and reload.
Options and saved sessions remain browser-managed; they are not exported to Git.
To end the trial, remove TabKnight from `chrome://extensions`. Its ignored local
build directory can then be deleted.

## Live website colors

The Vimium C native bridge delivers GitHub, Linear, Slack, and Groovenet theme CSS
alongside its settings. Rebuild once with `./scripts/setup-vimium-c`; if Chrome
asks, accept the added scripting/site permissions. The build reloads an already
connected extension. No separate extension or open Stylus installer is needed.
Disable the old **Dotfiles Desktop** color styles in Stylus to avoid competing
rules. The separate monospace style can remain enabled.

On macOS the native host reads system appearance for GitHub, Linear, Slack, and Gmail,
independently of their saved account theme and Chrome’s custom theme. On other
platforms the generated CSS uses `prefers-color-scheme`. Groovenet follows its app `.dark` class. The configured light/dark
pair comes from the machine-local selection (or the catalog default). Edits to
palettes, selection, and the CSS renderer are checked about once a second and
applied to open tabs; navigation reapplies them. Invalid input keeps the last
applied theme. The bridge generates CSS directly from palettes, so no exports
need committing. Native browser chrome is outside this bridge.

Only github.com, linear.app, app.slack.com, mail.google.com, and groovenet.home.arpa are supported. CSS is
inserted at user origin through Chrome's scripting API. Removing a site from the
catalog targets removes the injected CSS on the next update. Gmail message
bodies retain a light surface, preserving sender-defined formatting.

Linear uses the same palette as GitHub, including the configured light/dark
pair. Its override covers backgrounds, text, controls, borders and focus colors;
issue statuses and label colors retain Linear's own colors. It applies to the
web app at linear.app, not the native desktop app. Linear's generated StyleX
color variable names and legacy theme scopes are mapped in `linear_style` in `desktop-theme`; if an app
update renames them, refresh that mapping from the public app's theme module.
Rebuild with `./scripts/setup-vimium-c` after adding Linear so the extension has
the new domain mapping and host permission. Gmail is supported but disabled in
the default catalog targets.

Slack's web client at app.slack.com follows the same light/dark pair as GitHub
and Linear. Its Slack Kit tokens and legacy RGB variables receive palette
colors for surfaces, text, borders, links and focus states. Success, warning,
error and presence colors stay with Slack. Text uses Maple Mono NF at 13px and
medium weight (500), approximating Ghostty's size and extra stroke thickening.
Formatted message headings, quotes, code blocks, and app attachments also use
13px text, as do sidebar channel names, section headings, channel titles, and
thread reply labels.
Bold text, unread indicators, and icon fonts retain their own styling. Edit
`slack_style` in `zsh/.local/bin/desktop-theme` to adjust the typography.
This does not theme the native Slack app or slack.com marketing pages. Rebuild
with `./scripts/setup-vimium-c` once to enable the Slack domain and permission;
accept site access if Chrome prompts. Disable duplicate Stylus color themes.

The same bridge updates the existing SketchyBar Slack item every five seconds.
It reads Slack's unread sidebar markers and favicon, displaying a dot for
unread activity or a count when Slack exposes one in the tab title. Duplicate
tabs for the same workspace count once. Only a badge, tab count and heartbeat
are saved in the ignored `browser/extensions/.local/slack-status.json`; message
text, workspace names and URLs are not saved. The item hides when Slack tabs
close or the bridge stops reporting for 20 seconds. Keep each workspace open
to track its activity. Clicking the item or pressing Hyper-S (hold Caps Lock
and press S) focuses an existing Slack tab in Chrome, or opens one if needed.
Rebuild Vimium C and reload SketchyBar/Hammerspoon after this bridge update.

## Chrome frame and sidebar

Run `desktop-theme rose-pine` (or another family). Machine-local exports live in
`browser/extensions/.local/appearance/themes/`:

- `chrome-sidebar`: dark sidebar/frame, toolbar, and address field with readable
  light text. Stays dark in both OS appearances.
- `chrome-light` and `chrome-dark`: a single appearance throughout.
- `chrome`: the dark export when a light/dark pair is configured.

Open `chrome://extensions`, enable Developer mode, choose **Load unpacked**, and
select the desired folder. Keep that folder in place. Chrome imports a copy;
reapply after changing palettes. Native Chrome themes cannot run JavaScript and
this integration does not automatically switch or reload the browser frame.
The sidebar export stays dark across OS appearance changes; website
content follows OS appearance separately. Sidebar coverage depends on Chrome's
version; verify selected and background tabs, hover text, and an inactive window.
Return to the default in **Settings → Appearance → Reset to default**.

`desktop-theme --source-only` explicitly regenerates the older tracked exports
under `browser/themes/` and the Stylus `.user.css` files. Those files remain
available for manual import. Ordinary switches leave them untouched, saving the
selection in ignored `themes/.local/selection.json` instead. Other machines use
the catalog defaults until you select a local family there.

References: [Chrome themes](https://developer.chrome.com/docs/extensions/develop/ui/themes),
[Chrome CSS injection](https://developer.chrome.com/docs/extensions/reference/api/scripting).

## Browser monospace font

`mono-font.user.css` applies Maple Mono to code on github.com and linear.app,
including GitHub's source/diff views and comment editor. Normal interface text
keeps the website's font. It uses the locally installed Maple Mono family and
does not download fonts. It applies to browser tabs, not Linear's desktop app.

Install [Stylus](https://github.com/openstyles/stylus), open its **Manage** page,
and drag `mono-font.user.css` from Finder onto that page. Click **Install style**
if prompted, then refresh GitHub and Linear. This import method does not require
enabling access to all file URLs. See the [Stylus installation instructions](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#installing-local-files).

This style is separate from the `mono-font` command for desktop apps. To change
its font, edit `--dotfiles-mono` in the file and reimport it, or edit the installed
style in Stylus. Imports are copies; future dotfiles edits do not automatically
update the installed style. Website-specific selectors may need upkeep as sites
change; verify a GitHub diff and a Linear issue containing code after installing.
