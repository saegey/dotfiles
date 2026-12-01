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
The palette sits centered horizontally at 22% of the page height, caps its width
at 760px, and shows up to eight matches with titles and URLs, without previews.
Chrome restricts extension overlays on internal pages and the Chrome Web Store;
start testing on a normal website.

Edit `browser/extensions/vimium-c.css` for colors, fonts, and appearance. It uses
the extension's supported **Custom CSS for Vimium C UI** feature, with Rosé Pine
Dawn/Moon selected by Vimium C's dark-mode state. The trial explicitly enables
**Auto switch between light and dark mode** to follow system appearance;
the skin uses `body.has-dark`, so it also respects Vimium C's manual dark toggle
instead of depending on an embedding website's color scheme.
It takes layout inspiration from this
[Spotlight-style theme](https://github.com/gdh1995/vimium-c/discussions/1440).
The `--skin-*` variables control its colors and font. Edit the tracked CSS or
settings JSON and the running extension applies the change within about a
second. Saving these same preferences in Options writes them back into the
tracked files automatically. Colors are independent of `desktop-theme` exports.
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

## Chrome theme

`desktop-theme` exports a Chrome theme in `browser/themes/chrome/`.
With an active `terminal_themes` pair, this folder contains its dark palette;
`browser/themes/chrome-light/` and `browser/themes/chrome-dark/` contain the
individual appearances. `desktop-theme --terminal-preset NAME` regenerates all
three from the selected pair. Without a pair, the main folder uses the selected
shared desktop palette. Custom palettes use the same export. This changes
browser chrome (frame, toolbar, tabs, address field and new-tab colors), not
the content of websites.
The export includes solid active/inactive frame PNGs, explicit background-tab
colors, and neutral frame tints to improve coverage of Chrome's vertical tabs.
Chrome's native sidebar coverage varies by version; reapply the export to
check the result in the installed version.

To try it in your chosen Chrome profile:

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select this checkout's `browser/themes/chrome`
   directory (dark), or `browser/themes/chrome-light` / `chrome-dark` for a
   specific appearance. Each folder contains `manifest.json`.
3. Accept any theme confirmation Chrome shows.

The export is a theme-only extension: no scripts or permissions. It is an
imported copy; Chrome does not automatically follow edits to its manifest.
After changing the desktop palette, reapply the folder through **Load unpacked**
(or reload it if your Chrome version exposes that control). It applies per
profile. You can return to Chrome's default from **Settings → Appearance →
Reset to default**. Remove `chrome` from `themes/catalog.json` to stop exports.

Chrome custom themes do not automatically switch between these exports when
macOS appearance changes. Reapply the light or dark folder manually.
This is an export with manual application, not a live Chrome integration.
Vivaldi supports editable themes, ZIP imports and schedules, but its documented
interface does not provide an external command to apply arbitrary palette
changes live. Firefox offers a WebExtension `theme.update` API if a future
browser integration needs fully automatic color updates.

References: [Chrome themes](https://developer.chrome.com/docs/extensions/develop/ui/themes),
[Vivaldi themes](https://help.vivaldi.com/desktop/appearance-customization/browser-themes/),
[Firefox theme API](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/theme/update).

## GitHub website colors

`desktop-theme <id>` also generates `browser/github-theme.user.css` for Stylus.
It maps the shared palette onto GitHub's Primer color variables: page and panel
backgrounds, borders, text, links, buttons, syntax highlighting, and diff colors.
Additions and deletions retain separate tinted backgrounds. Light palettes use
light appearance. This style only applies to github.com and can be installed
alongside the existing monospace style below.

In Stylus, open **Manage**, then drag `github-theme.user.css` from Finder onto
that page and click **Install style**. Refresh a GitHub tab to check the result.
For changes to follow `desktop-theme`, enable **Live reload** in the installer
and keep that installer tab open. Current Chromium versions support watching
the individually dropped file, without enabling access to every file URL.
When the installer is closed, reimport the file after switching palettes.
Stylus stores an imported copy; regenerating the file alone does not change it.
See [Stylus local-file/live reload instructions](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#live-reload-on-the-fly-previewing).

Remove `github` from `themes/catalog.json` to stop generating this export;
disable the style in Stylus to restore GitHub's own colors. GitHub may add
components or change its CSS tokens, so check a repository, an issue, and a diff
after installing. This does not change your GitHub account appearance setting.
Token references: [Primer theme reference](https://primer.style/product/getting-started/react/theme-reference/).

## Gmail website colors

`desktop-theme <id>` generates `browser/gmail-theme.user.css` for Stylus.
Install it from **Stylus → Manage** by dragging the file onto that page, then
click **Install style**. As with the GitHub export, enable **Live reload** and
leave its installer tab open to follow palette changes; otherwise reimport.

The style is limited to mail.google.com. It colors Gmail's navigation, search,
inbox rows, menus, reading-pane chrome, and compose UI, preserving unread weight
and a distinct selected-row state. It supports both light and dark palettes.
Received message bodies stay on a light surface with dark default text;
sender-defined colors, links, images, and layouts remain intact. This keeps
rich newsletters and receipts readable without image inversion. Compose
formatting is inherited normally, rather than overriding every child element.

The export changes no Gmail settings or message data. Disable the style in
Stylus to restore Gmail's own appearance; remove `gmail` from
`themes/catalog.json` to stop exporting it. Gmail changes its generated class
names over time, so check an inbox, an opened message, and a compose window
after installing. Chat and other embedded Google apps are outside this style.

## Groovenet website colors

`desktop-theme <id>` generates `browser/groovenet-theme.user.css` for Stylus,
scoped to `groovenet.home.arpa`. It maps the shared desktop palette onto
Groovenet's `--gn-*` colors, including accent states and missing, analysis,
genre, and success badges. Muted text and badge foregrounds are adjusted toward
the palette's foreground for readable contrast.

In Chrome, open **Stylus → Manage**, drag `groovenet-theme.user.css` onto the
page, and click **Install style**. Refresh Groovenet. Enable **Live reload**
and keep the installer tab open to follow regenerated files; otherwise reimport
after switching desktop palettes.

With `terminal_themes` configured, Groovenet follows that light/dark pair
(currently Rosé Pine Dawn / Moon), using the app's `.dark` class to switch.
Without a pair, the selected desktop palette applies in both modes.
The style overrides palette variables without changing saved app settings.
Fonts, corners, layout, and shadows keep the app's values. The browser toolbar's
theme color remains controlled by Groovenet. The CSS variable names come from
the app's internal theming surface and may need updating when Groovenet changes.
Disable the style in Stylus to restore app colors; remove `groovenet` from
`themes/catalog.json` to stop exporting it.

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
