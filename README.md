# dotfiles

Personal configuration files managed with [GNU Stow](https://www.gnu.org/software/stow/).

## What's included

| Directory | Target | Description |
|-----------|--------|-------------|
| `zsh/` | `~/.zshrc`, `~/.zshrc.darwin`, etc. | Zsh config with starship, zoxide, direnv, mise, Atuin |
| `git/` | `~/.gitconfig`, `~/.gitignore` | Git config with opt-in SSH signing |
| `starship/` | `~/.config/starship.toml` | Starship prompt |
| `ghostty/` | `~/.config/ghostty/config` | Ghostty terminal |
| `aerospace/` | `~/.config/aerospace/aerospace.toml` | Keyboard-driven tiling on macOS |
| `dinky/` | `~/.config/dinky/dinky.toml` | Optional Dinky trial with native macOS Spaces |
| `sketchybar/` | `~/.config/sketchybar/` | Monochrome bar with Dinky workspaces and system status |
| `hammerspoon/` | `~/.hammerspoon/` | AeroSpace helpers, shortcut popup, and rounded screen corners |
| `karabiner/` | `~/.config/karabiner/karabiner.json` | Caps Lock as Hyper when held, Escape when tapped |
| `smb-archive/` | macOS LaunchAgent and `~/.local/bin/townhaus-archive-mount` | Reconnect the Townhaus SMB archive when Beelink is reachable |
| `ollama/` | macOS LaunchAgent | Ollama served on the LAN for Groovenet's local-model facts |
| `ghzinga/` | `~/.config/ghzinga/config.toml` | Ghzinga UI with Catppuccin theme |
| `gh-dash/` | `~/.config/gh-dash/config.yml` | gh-dash config |
| `herdr/` | `~/.config/herdr/config.toml`, `~/.local/bin/herdr-repo-tasks` | Herdr config and repository task picker |
| `hunk/` | `~/.config/hunk/config.toml` | Hunk diff viewer |
| `zed/` | `~/.config/zed/` | Zed editor settings and keymaps |
| `micro/` | `~/.config/micro/` | Micro trial: mouse, Sublime-style editing keys, Catppuccin Frappe |
| `ssh/` | `~/.ssh/config` | SSH agent routing with 1Password and opt-in native macOS keys |
| `tools/` | `~/.config/mise/config.toml` | Global mise tool versions |
| `npm/` | `~/.npmrc` | npm config |
| `bash/` | `~/.bash_profile`, `~/.bashrc`, etc. | Bash config |
| `claude/` | `~/.claude/settings.json` | Claude Code settings |
| `ttt/` | `~/.config/ttt/themes/catppuccin-mocha.json` | Catppuccin Mocha theme for TTT Editor |
| `btop/` | `~/.config/btop/themes/catppuccin_mocha.theme` | Catppuccin Mocha theme for btop |
| `supacode/settings.shared.json` | applied to `~/.supacode/settings.json` | Shared Supacode global preferences |

## Shared desktop themes

`desktop-theme` works like `mono-font`, with Catppuccin Mocha, Catppuccin Latte, Catppuccin
Frappé, Nord, Solarized Dark/Light, Everforest Dark Hard, Gruvbox Material Dark
Medium, Kanagawa, and Rosé Pine/Moon/Dawn palettes. The catalog and generated app configs record
the selected palette together; run `desktop-theme` to see the current selection.

```sh
desktop-theme                           # list palettes and enabled apps
desktop-theme rose-pine                  # shared Moon palette + Dawn/Moon pair
desktop-theme catppuccin                 # shared Mocha palette + Latte/Mocha pair
desktop-theme solarized                  # shared Solarized Dark + Light/Dark pair
desktop-theme nord --dry-run             # preview changes
desktop-theme nord                       # apply Nord
desktop-theme solarized-dark
desktop-theme solarized-light
desktop-theme rose-pine
desktop-theme rose-pine-moon
desktop-theme rose-pine-dawn              # light variant
desktop-theme frappe
desktop-theme everforest                 # green accent
desktop-theme gruvbox-material           # orange accent
desktop-theme kanagawa                   # blue accent
desktop-theme mocha                      # return to Mocha
desktop-theme --terminal-preset rose-pine  # Dawn / Moon
desktop-theme --terminal-preset catppuccin # Latte / Mocha
desktop-theme --terminal-preset solarized  # Solarized Light / Dark
desktop-theme --terminal-preset catppuccin --dry-run
desktop-theme --check                    # check selected palette for drift
desktop-theme --slack                    # print selected palette for Slack import
desktop-theme mocha --slack              # print Mocha without changing the desktop
```

The `zsh` Stow package installs the command in `~/.local/bin`. You can also
run `./zsh/.local/bin/desktop-theme` directly. Edit `themes/catalog.json` to
enable or disable targets. The initial list covers standalone Ghostty,
Herdr TUI, Zed, Dinky borders, SketchyBar, Hammerspoon's shortcut
overlay, GH Dash, Hunk, and Starship. Ghzinga, Micro, btop, TTT, AeroSpace,
and Kiri are outside this list. Zed's icon theme stays independent.
Chrome receives a theme export in `browser/themes/chrome`, with a manual
load/reapply step in Chrome; see [browser appearance](browser/README.md).
GitHub receives `browser/github-theme.user.css` for Stylus, including page,
code, and diff colors. Import it once and use the installer's Live reload with
its tab open to follow palette changes, or reimport after changing themes.
Gmail receives `browser/gmail-theme.user.css` through the same workflow for
its inbox, navigation, and compose UI; received email bodies retain a light
reading surface. See [browser appearance](browser/README.md) for installation.
Groovenet receives `browser/groovenet-theme.user.css` through the same Stylus
workflow, mapping desktop colors onto its palette, accent, and status variables.
Codex CLI uses its built-in `ansi` syntax theme while `terminal_themes` is
configured, so code colors use the terminal's active ANSI palette.
For running sessions, use `/theme` and select `ansi` once. Codex can still cache
input and message backgrounds across a live terminal appearance change; if those
stay unreadable, exit Codex and resume the conversation with `codex resume`.
This is a Codex rendering limitation, separate from Herdr's theme settings.
Herdr's personal `main-music` layout enables window blur. Generated themes use
one 90% opaque canvas across the terminal area and its gutters, plus a solid
sidebar. Ghostty remains at `background-opacity = 0.96`. The layout's
`terminal_opacity = 0` and transparent `terminal_surface` avoid duplicate fills;
text and explicit application backgrounds stay opaque. Herdr's native blur
does not expose Ghostty's blur-radius control.
Herdr's `minimum_contrast` is set to `4.5` to keep text readable against stale
backgrounds without restarting Codex. This can adjust low-contrast text colors
in all Herdr terminals; it does not refresh Codex's cached backgrounds.
Without `terminal_themes`, `desktop-theme` selects its generated
`dotfiles-desktop` syntax theme instead. The generated `.tmTheme` export is
retained in `codex/.codex/themes/` and installed under `$CODEX_HOME/themes`
(default `~/.codex/themes`) for existing local configs. Other local settings are
preserved. `--source-only` only exports the theme in this checkout. The Codex
desktop app is separate from this integration.
For Slack, `desktop-theme --slack` prints four import colors: navigation,
selected items, presence, and notifications. Normal theme-switch output also
includes the import string, ready to copy. Paste them into Slack's
**Preferences → Appearance → Custom theme → Import theme**. On macOS,
`desktop-theme --slack | pbcopy` copies them. This mode only prints colors;
it does not change files or apply a desktop theme. Slack adapts imported
colors for contrast, so the result may differ from the exact source palette.

The command generates native Ghostty, Herdr app, and Zed theme files from
one palette, updates the other apps' color settings, and puts Hunk in
`terminal` theme mode. Starship's existing named ANSI colors follow the
terminal palette without needing separate color settings. These are shared
palette adaptations, rather than exact copies of every app's upstream port.
Ghostty, Herdr TUI, and the Herdr desktop app follow the system appearance.
Choose a pair with `desktop-theme --terminal-preset NAME`:

| Preset | Light | Dark |
|--------|-------|------|
| `rose-pine` | Rosé Pine Dawn | Rosé Pine Moon |
| `catppuccin` | Catppuccin Latte | Catppuccin Mocha |
| `solarized` | Solarized Light | Solarized Dark |

Rosé Pine is the initial selection. The pairs live in `terminal_presets` in
`themes/catalog.json`; `terminal_themes` records the active pair. Selecting a
terminal preset also updates Dinky's focus border and Hammerspoon's shortcut
overlay using the pair's dark accent, keeping the shared palette for other apps
unchanged. Dinky reloads on save; reload Hammerspoon for overlay changes.
Chrome exports also follow the preset: reapply the generated `chrome-light`,
`chrome-dark`, or `chrome-sidebar` folder under
`browser/extensions/.local/appearance/themes/` in Chrome. The sidebar variant
uses a dark frame, toolbar, and address field in both OS appearances. These are
manual exports; Chrome does not automatically switch custom themes with macOS
appearance.
Family commands (`desktop-theme rose-pine`, `catppuccin`, or `solarized`) select
the pair and apply its dark palette to the other enabled apps. Individual
`desktop-theme PALETTE` commands preserve the active terminal pair. Remove
`terminal_themes` to return terminals to the single selected desktop palette.
All pairs use the same generated theme names, so the existing Herdr layout
selection continues to work when changing presets. Herdr's contrast adjustment
and Codex's `ansi` syntax theme apply to every pair.

Herdr follows the host terminal's appearance notifications. Reload Ghostty
with Command-Shift-comma and choose `reload config` in Herdr after setup.
Herdr's theme picker saves a per-layout choice that overrides settings.json.
For an existing layout with an older manual selection, set both halves once:
`herdr-app do app.theme --name dotfiles-desktop-light` followed by
`herdr-app do app.theme --name dotfiles-desktop-dark`.
This does not change macOS appearance.

Fonts, bindings, opacity, sizes, app assignments, and other settings are
preserved. Ordinary switches update local configs and assets, preserving tracked
templates.
The selection is saved in Git-ignored `themes/.local/selection.json`; palette
definitions and the shared defaults remain in `themes/catalog.json`. Stow links
for affected configs are materialized as local copies on first application,
including directory links such as Ghostty. Future template changes must be
merged into these local copies; Stow no longer manages those detached paths.
Symlinks outside this checkout are refused. All targets are rendered and checked
before writing; a write failure rolls earlier files back. Use `--source-only`
explicitly to regenerate tracked templates and update the shared default selection
for other machines. Local switches and OS appearance
changes create no tracked theme diffs. Existing uncommitted exports are preserved;
review those separately rather than resetting unrelated work.

After switching, the command runs `sketchybar --reload`, explicitly applies
the theme to the running Herdr app, and asks running standalone Ghostty
processes to reload with SIGUSR2.
Ghostty's existing native macOS config in
`~/Library/Application Support/com.mitchellh.ghostty/` is updated too, so its
theme setting cannot override the shared selection; fonts and other fields
are preserved. Use `--no-reload` to save changes without applying them live.
Preview, check, and source-only modes never send live commands.

Reload Dinky with Option-Shift-R and Hammerspoon with its Reload Config action.
Zed watches its settings. Reopen
GH Dash and Hunk; reload Herdr TUI's config or restart its UI when convenient.
The switcher does not restart apps or interrupt running terminals.

To experiment with your own theme:

```sh
desktop-theme --create my-theme --from mocha
# Edit themes/palettes/my-theme.json, then:
desktop-theme my-theme --dry-run
desktop-theme my-theme
```

A custom palette inherits unchanged colors, so only a few overrides are needed:

```json
{
  "name": "My Theme",
  "extends": "mocha",
  "colors": {
    "accent": "#89b4fa",
    "background": "#171723"
  }
}
```

See `themes/palettes/mocha.json` for the complete set of color roles. Each
color must be `#rrggbb`; unknown keys and inheritance cycles fail before
anything changes. Custom palette JSON is data, with no shell commands or code.
Palette references: [Catppuccin](https://catppuccin.com/palette/),
[Nord](https://www.nordtheme.com/docs/colors-and-palettes/), and
[Solarized](https://ethanschoonover.com/solarized/).

Everforest, Gruvbox Material, and Kanagawa use Base16 definitions from
[Tinted Theming](https://github.com/tinted-theming/schemes). A palette can provide
a `base16` object containing exactly `base00` through `base0F`, each as `#rrggbb`.
The switcher maps these to shared desktop roles; optional `colors` overrides
take precedence, including when inheriting with `extends`. The default accent
is `base0D`; Everforest uses its green and Gruvbox Material its orange. Kanagawa
uses its foreground for bright white because its Base16 `base07` is a muted grey.
These definitions work with every existing target, including the Codex syntax
theme and Chrome export. Applying them does not fetch anything from the network.

Solarized Light shares Solarized Dark's accent colors with a cream background
and dark text. Herdr app and the generated Zed theme automatically use light
appearance for light palettes; switching back restores dark appearance. Terminal
white color roles are adapted for readable text on the light background.

The three [Rosé Pine variants](https://rosepinetheme.com/en/palette/) use the
official palettes with rose accents and highlight-medium selection backgrounds.
Rosé Pine and Moon are dark; Dawn uses light appearance. Terminal colors follow
the upstream roles (love/red, pine/green, foam/blue, rose/cyan, iris/magenta,
gold/yellow); the shared orange role uses gold. Dawn uses dark neutral text
for terminal white roles so status lines stay readable on the light background.

## Shared monospace font

`fonts/monospace.json` defines the selected font and the available families:
JetBrains Mono, Iosevka, Space Mono, Commit Mono, Monaspace Argon, Maple Mono,
Maple Mono NF, and 0xProto. Maple Mono NF is currently selected. Their Homebrew casks are included
in `Brewfile`. To install just the trial fonts:

```sh
brew install --cask font-iosevka font-space-mono font-commit-mono
brew install --cask font-monaspace font-maple-mono font-0xproto
brew install --cask font-maple-mono-nf
```

The `zsh` Stow package installs `mono-font` in `~/.local/bin`. From this checkout
you can also run `./zsh/.local/bin/mono-font` directly.

```sh
mono-font                       # list choices; * marks the selection
mono-font iosevka --dry-run      # preview
mono-font iosevka
mono-font space-mono
mono-font commit-mono
mono-font monaspace-argon
mono-font maple-mono
mono-font maple-mono-nf          # Maple Mono with prompt icons
mono-font 0xproto
mono-font jetbrains-mono         # switch back to JetBrains Mono
mono-font --check               # exit nonzero if app configs have drifted
```

Switching updates the selection and the source configs for Ghostty, Zed
(UI, editor, terminal), Herdr app (UI and terminal), Hammerspoon's shortcut
visor, and SketchyBar. Comments, sizes, and unrelated settings are preserved.
SketchyBar uses Medium where available and Regular for Space Mono, Commit
Mono, and 0xProto. Nerd Font icons stay separate. The command does not install fonts.

Stowed configs follow these edits immediately. Existing regular config copies
in your home directory are updated too; Herdr's local settings keep their other
fields. Missing configs are skipped, and symlinks pointing outside this checkout
are refused. Use `--source-only` to update or check only the checkout.
Reload Ghostty's configuration,
Hammerspoon, and SketchyBar after switching; restart Zed or Herdr if they do
not pick up the changes. After editing the catalog directly, run `mono-font --dry-run`
to preview and `mono-font <selected-id>` to apply it. Changes are ordinary
Git diffs; commit the catalog and updated configs together.

If you installed a font while Herdr was running, fully quit and reopen the app
so it can discover the new family. Its core terminals keep running while the
window is closed. Opening a new tab alone may still use the cached font list.

The Starship prompt uses Nerd Font folder, read-only lock, Git branch, AWS,
and command-duration icons. Select `mono-font maple-mono-nf` for the patched
Maple Mono family. The two-line layout, Git status counts, AWS profile aliases,
AWS config warning, and green/red prompt indicator stay in place. Starship
reads its config on each prompt; press Enter after an edit to see the change.

## Micro editor trial

Micro is included in `Brewfile`. Install and link its settings with:

```sh
brew install micro
./bootstrap.sh --apply --packages micro
micro path/to/file.py
micro path/to/file.py:42
```

It inherits the terminal's font (currently Maple Mono NF in Herdr), supports
mouse selection and scrolling, and uses the macOS clipboard via pbcopy/pbpaste.
The configuration adds a few Sublime-style actions using Ctrl rather than
Command, so Herdr's existing Command shortcuts keep working:

| Shortcut | Action |
|----------|--------|
| Ctrl+S / Ctrl+Q | Save / close file (quit when last file closes) |
| Ctrl+O | Open another file |
| Ctrl+F | Find; Ctrl+N / Ctrl+P for next / previous match |
| Ctrl+D | Add a cursor at the next matching occurrence |
| Ctrl+L | Select line |
| Ctrl+G | Go to line |
| Option+Shift+D | Duplicate line |
| Ctrl+R | Open replace command; enter `old new` or quoted strings |
| Ctrl+Z / Ctrl+Y | Undo / redo |
| Ctrl+E | Command bar; try `vsplit file.py` or `help` |
| F1 | Toggle help |

Zed remains `EDITOR`/`VISUAL` while Micro is on trial. Micro stores backups,
cursor locations, and other runtime state locally; only its settings, bindings,
and color scheme are Stowed.

## macOS file associations

`macos/file-associations.json` assigns common text and code files (including
Markdown, JSON, XML, YAML, Python, and shell scripts) to Zed instead of Xcode.
Finder requires a GUI application; this is separate from the Micro terminal
trial. Xcode project files, Swift files, and browser URL handlers are not listed.

```sh
brew install duti
./scripts/set-file-associations          # preview
./scripts/set-file-associations --apply  # save previous handlers, then apply
./scripts/set-file-associations --check  # detect drift
```

If installing/updating another app changes your defaults, rerun `--apply`.
Previous handlers are saved under `~/.local/state/dotfiles/file-associations-*.json`.
To restore a particular entry, run `duti -s <previous-bundle-id> .<extension> all`.
Extensions with no previous handler are recorded as null. The list covers
registered types supported by macOS; dynamically registered or unknown file
types may be rejected by duti and are reported without blocking other types.
Use `--app <bundle-id>` to try another installed GUI editor later.

## Installation

```sh
git clone https://github.com/saegey/dotfiles.git ~/.dotfiles
cd ~/.dotfiles
./bootstrap.sh
```

`./bootstrap.sh` previews the safe starter set (`zsh`, `npm`, `hunk`, `gh-dash`) without changing anything. `./bootstrap.sh --apply` links only those packages. GNU Stow must already be installed; any conflicting existing file aborts the entire operation. Bootstrap does **not** install software, change your login shell, or run the macOS/Homebrew or Linux package scripts.

`./bootstrap.brew.sh` installs the standard Homebrew bundle. The Beszel Agent
from the `henrygd/beszel` tap is opt-in: run
`INSTALL_BESZEL=1 ./bootstrap.brew.sh` on the personal Mac you want to monitor.
Running the script without that variable leaves the agent off the work laptop.

OpenLogi replaces Logitech Options+ for supported Logitech peripherals and is
included in `Brewfile` (`brew install --cask openlogi`). Quit and uninstall
Options+ before running OpenLogi so the two do not compete for the device.
On first launch, grant **OpenLogi Agent** Accessibility and Input Monitoring
in System Settings → Privacy & Security. See the
[OpenLogi installation guide](https://openlogi.org/docs/installation).

The MX Master 3S / MX Keys S setup lives in `~/.config/openlogi/config.toml`.
It uses SmartShift in ratchet mode with release threshold 16, native
horizontal thumb scrolling, and a thumb-button click for Mission Control.
Back/Forward retain browser navigation by default; with Herdr focused they
send Cmd-Option-[ / Cmd-Option-] to switch spaces. Profiles follow the focused
application. The keyboard keeps the Mac layout; function-row behavior and
backlight settings remain unchanged. Mouse DPI remains at the user's setting.

Use OpenLogi's API or GUI for device settings: version 0.9 requires a
`tunable_torque` field even for the MX Master 3S, which has no tunable torque.
The API saves this as `0`. If scrolling stops after replacing Options+, switch
the mouse off and back on to clear temporary device reporting modes.

Select additional packages explicitly after reviewing their configs and existing files:

```sh
./bootstrap.sh --packages git ssh         # preview
./bootstrap.sh --apply --packages git ssh # link only if conflict-free
./bootstrap.sh --apply --packages aerospace hammerspoon # macOS only
./bootstrap.sh --apply --packages smb-archive       # optional macOS SMB auto-mount
./bootstrap.sh --apply --packages ollama            # optional Ollama on the LAN
./bootstrap.sh --apply --packages ttt                # TTT theme
./bootstrap.sh --apply --packages btop               # btop theme
./bootstrap.sh --apply --packages ghzinga            # Ghzinga theme
```

The TTT package links the Catppuccin Mocha theme without replacing your
`settings.json`. Select `catppuccin-mocha` in **View → Switch Theme**, or set
`"theme": "catppuccin-mocha"` in `~/.config/ttt/settings.json` to make it the
default.

The btop package links only the theme file, preserving your existing
`btop.conf`. In btop, press `Esc`, choose **Options**, then select
`catppuccin_mocha` as the color theme.

### Sync OpenLogi and mouse tracking between Macs

Use a private Git checkout for the Stow package. The live OpenLogi TOML contains
device serials and is updated when you change bindings or DPI in the app.
OpenLogi 0.9 preserves the Stow symlink when it saves. Use the same OpenLogi
version on both Macs so both can read the same config schema.

On the Mac whose settings you want to keep, quit OpenLogi and run these commands
from this dotfiles checkout. Set `shared` to your private Git checkout.

```sh
shared="$HOME/.private-dotfiles"
mkdir -p "$shared/openlogi/.config/openlogi"
cp -p "$HOME/.config/openlogi/config.toml" "$shared/openlogi/.config/openlogi/config.toml"
./scripts/openlogi-mouse-defaults capture "$shared/mouse.plist"
```

Commit and push only `openlogi/.config/openlogi/config.toml` and `mouse.plist` to
the private repo. OpenLogi also creates a lock file beside the TOML, which can
stay local. On both Macs, with OpenLogi closed and the private checkout up to
date, move the existing regular `config.toml` to a backup, then link the package.

```sh
stow --simulate --verbose --no-folding --dir "$shared" --target "$HOME" openlogi
stow --no-folding --dir "$shared" --target "$HOME" openlogi
```

Open OpenLogi to load the linked configuration. Future changes saved in the app
can be committed to the private repo. Pull them on the other Mac and reopen
OpenLogi to reload the updated file.

On the other Mac, apply the captured tracking speed and acceleration with the
following command. Log out and back in if the pointer does not pick up the change.

```sh
./scripts/openlogi-mouse-defaults apply "$shared/mouse.plist"
```

To sync a later tracking change, capture again on the Mac where you made it and
apply the updated plist after pulling. The plist carries only the two mouse
preferences.

## Caps Lock / Hyper (macOS)

```sh
brew install --cask hammerspoon
./bootstrap.sh --apply --packages hammerspoon
open -a Hammerspoon
```

Grant Hammerspoon Accessibility permission. The `caps-hyper.lua` module uses
macOS's built-in `hidutil` to map Caps Lock to F18, then intercepts that key:
a quick tap (under 250 ms) sends Escape; holding it with another key adds
Control+Option+Shift+Command (Hyper), without a hold delay. Existing unrelated
`hidutil` mappings are preserved, and a conflicting Caps Lock mapping is refused.
Hammerspoon restores Caps Lock on a normal quit/reload, reapplies the mapping on
wake and USB connection, and starts at login. Leave Caps Lock unchanged in macOS
Keyboard → Modifier Keys. F18 is reserved for this mapping while it is active.
Secure Input can prevent Hammerspoon from intercepting keys in password fields.

The optional `karabiner` package and Brewfile cask remain available, but its
Caps Lock rule is disabled to avoid double remapping. This machine's extension
allowlist currently blocks its virtual keyboard driver. If switching back after
approval, remove the Hammerspoon Caps Hyper startup block before enabling the
Karabiner rule. Existing Karabiner configs must be merged or backed up before
linking; bootstrap will refuse a conflicting file.

With the Hammerspoon package linked and loaded, hold Caps Lock and press
**H** for Herdr, **T** for Ghostty, **B** for Chrome, **L** for Linear, **S** for Slack,
**P** for 1Password, or **K** for Secretive. Each shortcut focuses or launches
the app; Dinky handles workspace switching and placement of new windows.
Command+Tab opens Tuna search instead of the macOS app switcher. Type an app
name and press Return to switch; Escape dismisses Tuna.
Command+[ toggles Chrome's vertical tab sidebar through its View menu, so
Slack and other web apps cannot consume the forwarded sidebar shortcut.
Command+Option+/ toggles the persistent two-column shortcut overlay, including
app launchers, dedicated spaces, window controls, and Herdr shortcuts. Escape
closes it. The panel centers inside the usable screen area, with text capped at
14pt and scaled down as needed. An open panel resizes when displays change.

Inside Herdr, Command+D splits right and Command+Shift+D splits down.
Command+Option+Arrow keys focus the pane in that direction; the original
Control+B then H/J/K/L bindings also work. Ghostty's own bindings for these
chords are unbound so Herdr can receive them. Reload
Ghostty's configuration and run `herdr server reload-config` after linking changes.

The personal Herdr tab bar opens the active space in Zed, using its saved SSH
destination for remote projects. The Hunk button and Command+Shift+G open a
review chooser for local main, origin/main, staged, unstaged, all uncommitted
changes, or the latest commit. Install with
`python3 scripts/setup-herdr-app-zed --apply`; it backs up the active personal
layout and keybindings before replacing the Files/Changes panel.
See the [Zed and Hunk tabs guide](herdr-app/.config/herdr-app/mods/zed-tabs/README.md).

`python3 scripts/setup-screenshot-clipboard --apply` makes Command+Shift+4 copy a selected
screenshot to the clipboard; add Control to save a file. The macOS defaults
script applies this setting and preserves a backup of the original shortcuts.
With `./scripts/setup-git-hooks --apply` enabled for the checkout, merge and rebase
pulls that update the checkout also apply these two shortcuts on macOS.

`release-notes-slack [tag]` formats GitHub release notes for Slack and copies
them to the clipboard, including links to PRs and Linear tickets. It defaults
to the latest SkySafe Cloud release; use `--repo`, `--linear`, and `--prefix`
for other projects, or `--no-copy` to print only.

## Dinky trial (macOS)

Install [Dinky](https://dinky.rodeo/) and link its config:

```sh
brew install --cask mikker/tap/dinky
./bootstrap.sh --apply --packages dinky
```

Quit AeroSpace and JankyBorders before opening Dinky (`open -a dinky`), then
grant Accessibility access when asked. Hammerspoon can stay running: its
AeroSpace layout helper pauses while Dinky runs, and the Command-Option-/
shortcut popup shows Dinky's bindings. Reload Hammerspoon after updating its
config.

Hold Caps Lock (Hyper) and press an arrow to focus a tiled window in that
direction on the current Dinky space and display. Option-H/J/K/L uses the same
Hammerspoon handler. Floating windows are excluded, and focus stays put when
there is no tile in that direction. These shortcuts move between app windows;
Command-Option-arrows still move between Herdr panes inside a Ghostty window.

This config keeps the Option-based focus, movement, workspace, fullscreen,
resize and layout shortcuts, 20-point inner gaps, 10-point outer gaps (42 at
the top for SketchyBar), and Catppuccin borders. Dinky 0.35 uses five virtual
workspaces on a single native macOS desktop per display. When upgrading from
native Spaces, gather existing windows onto that desktop in Mission Control;
otherwise switching Dinky workspaces can leave windows on another native desktop.
Option-S cycles dwindle and scrolling; Option-Comma cycles accordion orientation. Option-Shift-N moves the window to the next display
and follows it. AeroSpace's Option-Shift-Tab command to move a whole workspace
to another monitor has no binding here.

The `display-changed` hook waits two seconds after docking or undocking, then
reloads Dinky and re-tiles the windows. This works around stale window/workspace
state after display migration in Dinky 0.35. The hook also refreshes SketchyBar.

Run `dinky doctor` to check the config and macOS permissions. Dinky's virtual
workspace numbers are independent of native desktop ordering in Mission Control.

Dinky's login startup is off during the trial. To return to AeroSpace, quit
Dinky, run `open -a AeroSpace`, and restart JankyBorders if desired. AeroSpace's
config and login startup remain in place. Dinky restores the windows it
managed on exit; additional native Spaces may remain if they contain windows.

## SketchyBar (macOS)

```sh
brew install felixkratz/formulae/sketchybar media-control switchaudio-osx jq
# If JetBrains Mono is not already installed:
brew install --cask font-jetbrains-mono
./bootstrap.sh --apply --packages sketchybar
brew services start sketchybar
```

The monochrome bar follows macOS appearance. Light mode uses a translucent
menu-bar gray with dark text and icons. Dark mode uses black at 80% opacity
with white text and icons. `desktop-theme` preserves both palettes.
The bar uses Maple Mono NF and shows clickable Dinky workspaces
1–5, the active app, Now Playing, network and Tailscale status, audio output,
Homebrew updates, volume, and a clock. Battery status appears only when the Mac
has a battery. Click volume to toggle mute, or the clock to open Calendar.

- **Sun/moon:** click to toggle macOS light/dark appearance. The icon shows the
  current mode and follows changes made in System Settings too. Herdr and Ghostty
  follow the OS using the selected theme pair. macOS may ask for permission for
  SketchyBar/osascript to control System Events on the first click.

- **NET:** active connection type (Wi-Fi, LAN, or VPN), or Offline when there is
  no default route. Refreshes every 10 seconds; click to open Network settings.
  This reports the local connection, not an external internet connectivity test.
- **SLACK:** mirrors the running Slack app's Dock badge, showing a count or an
  unread dot. Hides when the badge clears or Slack is closed; refreshes every
  five seconds and when switching apps. Click to open Slack. Requires Slack's
  app-icon badge to be enabled, but no Slack API credentials. The count follows
  Slack's notification settings rather than counting every unread message.
- **TS:** Tailscale connection status, with Exit when using an online exit node.
  Refreshes every 15 seconds; click to open Tailscale. Uses the installed app's
  CLI, so no second Tailscale installation is needed.
- **OUT:** current audio output. Click to choose an available device; the current
  output is marked with a check. Refreshes every 15 seconds and on volume changes.
- **BREW:** number of outdated formulae and casks. Checks hourly and when clicked;
  click to see package names and available versions. Uses Homebrew's local index,
  refreshed by `brew update`, and never installs upgrades automatically.

The center music item uses `media-control` to read macOS Now Playing from apps
such as Music, Spotify, and supported browsers. It shows the title and artist,
refreshes every five seconds, and toggles play/pause when clicked. It hides when
no track metadata is available; apps playing audio without publishing Now Playing
information cannot provide track titles.

Dinky's workspace, focus, startup and display hooks update the bar. A 30-second
fallback refresh handles Dinky being stopped or relaunched. Keep **Displays
have separate Spaces** enabled, and set the native menu bar to automatically
hide. [sketchybar-menubar](https://github.com/sahil30488/sketchybar-menubar)
automatically hides SketchyBar while the native menu bar or its dropdowns are
open, then restores it when they close. Install and start its login service with:

```sh
brew install sahil30488/tap/sketchybar-menubar
brew services start sketchybar-menubar
```

On macOS 27, MenuBarAgent's invisible reveal strip can intercept clicks even
with `topmost=on`. Until [SketchyBar PR #892](https://github.com/FelixKratz/SketchyBar/pull/892)
is released, install the pinned fix separately with:

```sh
scripts/setup-sketchybar-menubar-fix --apply
```

This builds revision `527f407d40f3364366e34914a4b5a1950ace1feb`, stops the Homebrew
SketchyBar service, and starts `local.dotfiles.sketchybar-menubar-fix` at login.
The original Homebrew binary remains installed; CLI commands use the same running
bar. The fix places SketchyBar above the reveal strip while native menus are hidden
and lowers it when they appear. The helper handles hiding and restoring the bar;
the config requests a visibility resync after each reload.

To return to the Homebrew service after the fix ships upstream, run
`scripts/setup-sketchybar-menubar-fix --restore --apply`.
While using the local fix, restart it with
`launchctl kickstart -k gui/$(id -u)/local.dotfiles.sketchybar-menubar-fix` instead
of `brew services restart sketchybar`. Logs are in
`~/.local/state/dotfiles/sketchybar-fix.*.log`.

To disable automatic switching, run `brew services stop sketchybar-menubar`.
The helper's log is at `$(brew --prefix)/var/log/sketchybar-menubar.log`.
If the bar is ever left hidden, restore it with `sketchybar --bar hidden=off`.

The Dinky config reserves 42 points at the top for the 30-point external bar.
On notched laptop displays, the bar fits in the 32-point strip beside the
camera housing. A continuous monochrome background extends to the screen edges,
with no outer margin, top offset, rounded corners, or border. A 220-point
notch reservation keeps content clear of the camera. Workspaces and the active app stay on the left; shorter Now
Playing text, status items, and a compact 24-hour clock stay on the right. The name label, full date/time,
volume, and audio-output widgets appear only on external displays, where the
full-width bar matches the native menu bar height and keeps Now Playing centered. Display
associations refresh automatically when docking or undocking. Dinky uses a
10-point top gap on the built-in screen to reclaim the space below the notch.

Reload changes with `sketchybar --reload`. Stop it with
`brew services stop sketchybar`; if keeping Dinky without the bar, set
`gaps.outer` back to `10` in `dinky/.config/dinky/dinky.toml`.

## macOS preferences

Hide desktop icons independently of the Desktop & Dock checkbox:

```sh
./scripts/macos-defaults.sh
```

This restarts Finder; files remain accessible in `~/Desktop`.
`bootstrap.darwin.sh` also applies this preference. `bootstrap.sh` only links
configs and does not apply system preferences.

To show icons again:

```sh
defaults write com.apple.finder CreateDesktop -bool true
killall Finder
```

## Matcha email trial

The email client is the fully qualified Homebrew cask
`floatpane/matcha/matcha`; plain `brew install matcha` installs an unrelated RSS
tool. Launch it with `matcha` and add Gmail from its account settings using
OAuth2 or a Google app password. Enter credentials locally in Matcha; account
configuration and tokens are not managed by Stow.

`desktop-theme` exports `matcha/.config/matcha/themes/dotfiles-desktop.json` and
installs it when `~/.config/matcha` exists. Select **Dotfiles Desktop** in
**Settings → Theme** once; restart Matcha after changing the desktop palette.
The terminal supplies the background. The switcher only updates this theme
file, leaving account settings and encrypted configuration untouched.

Official [installation](https://github.com/floatpane/matcha/blob/master/docs/docs/installation.md)
and [Gmail setup](https://github.com/floatpane/matcha/blob/master/docs/docs/setup-guides/gmail.md).

## Coding CLIs

Manually maintained agent skills live in [`skills/`](skills/README.md), split
into shared, Codex, and Claude folders. Install links for both agents with
`./scripts/setup-agent-skills --apply` (omit `--apply` to preview). This includes
Matcha's official `send-email` skill, using locally configured email accounts.

Codex and Claude Code use native binaries managed by the global mise config
in `tools/.config/mise/config.toml`. After linking the `tools` package, install
and update them with:

```sh
mise install codex claude
mise upgrade codex claude
```

Claude's background updater is disabled in `claude/.claude/settings.json` so
mise owns its version. Use mise for updates and avoid additional npm, pnpm,
Homebrew, or standalone installations of these CLIs.

Tool requests stay in the checked-in mise TOML files. Generated `mise.lock`
files and package lock metadata stay local to each machine.

Install the shared CLI footer with:

```sh
./scripts/setup-agent-statuslines          # preview
./scripts/setup-agent-statuslines --apply  # save, backing up local files
```

Both show model plus reasoning effort, directory, context remaining/used, and
the five-hour allowance remaining. There is no branch or duplicate model label.
Claude omits unavailable session fields and uses terminal ANSI colors, so its
footer follows `desktop-theme`. The installer merges settings and installs
`claude/.claude/statusline-command.py`; existing hooks and unrelated preferences
are preserved. Codex uses `$CODEX_HOME` when set. Restart Codex to load saved
settings, or customize its footer interactively with `/statusline`. In Claude,
`/statusline <description>` generates a replacement script for a different layout.

References: [Codex status line](https://learn.chatgpt.com/docs/developer-commands?surface=cli#configure-footer-items-with-statusline),
[Claude status line](https://code.claude.com/docs/en/statusline).

## Groovenet CLI

The Stow-managed global mise config manages `@groovenet/cli` and
`@groovenet/player` with `latest`, making them available outside this dotfiles
checkout and independently of Node's global npm packages. Link it with
`./bootstrap.sh --apply --packages tools`; no root `mise.toml` is needed.
Its package-specific `allow_low_downloads` option permits installation despite
the CLI's low npm download count.

```sh
mise install npm:@groovenet/cli npm:@groovenet/player
groovenet --version
mise upgrade npm:@groovenet/cli npm:@groovenet/player
```

For an explicit version pin, change the entry in `tools/.config/mise/config.toml`
and commit it. Avoid also installing these tools with `npm install -g`.

## Ollama on the LAN (macOS)

The optional `ollama` Stow package runs `ollama serve` as its own LaunchAgent
with `OLLAMA_HOST=192.168.2.169:11434`, so Groovenet on Beelink can reach it at this
Mac's fixed LAN address (`OLLAMA_URL` in Beelink's `.env.host`). Reserve this IP
in DHCP; on another Mac, change the plist to that machine's reserved LAN IP.
The service binds only to that address, rather than every network interface.
It keeps Homebrew's
flash-attention and q8_0 KV cache settings. Homebrew's own service rewrites its
plist on every restart and upgrade, so it stays stopped; running both would
fight over the port. Ollama has no authentication: any device that can reach
this LAN address can use it. Restricting access to Beelink requires separate
firewall rules.

```sh
INSTALL_OLLAMA=1 ./bootstrap.brew.sh
brew services stop ollama
./bootstrap.sh --apply --packages ollama
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.saegey.ollama.plist"
curl -fsS http://192.168.2.169:11434/api/tags
```

To stop it, run `launchctl bootout "gui/$(id -u)/com.saegey.ollama"`.
After changing the bind address on an existing installation, boot it out and
run the `launchctl bootstrap` command above again. Local CLI commands also need
`OLLAMA_HOST=192.168.2.169:11434`, since it no longer listens on localhost.

## Townhaus archive mount (macOS)

The optional `smb-archive` Stow package checks Beelink's LAN address
`192.168.2.151`, then its Tailscale address `100.117.118.15`, on SMB port 445
at login and every two minutes. It mounts the first reachable address as the
`archive` share. Connect once in Finder and choose to save the `saegey` SMB
password in Keychain; the LaunchAgent can then reconnect without storing a
password in dotfiles. The first mount may prompt for credentials.

Install and load it with:

```sh
./bootstrap.sh --apply --packages smb-archive
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.saegey.townhaus-archive.plist"
```

The agent is reloaded automatically at the next login. To stop it, run
`launchctl bootout "gui/$(id -u)/com.saegey.townhaus-archive"`. iOS Files does not
automatically mount SMB shares from dotfiles; connect to
`smb://192.168.2.151/archive` at home or `smb://100.117.118.15/archive` over
Tailscale from **Browse → … → Connect to Server**, then save the server in Files.

On Omarchy, keep its `~/.bashrc`, Ghostty config, and other existing configurations unless you intentionally migrate them. In particular, do **not** Stow `bash` or `ghostty` over Omarchy's files. If staying on Bash, integrate `atuin init bash` into the existing `~/.bashrc` rather than replacing it. For Zsh, install it separately, link the `zsh` package, test with `zsh`, then optionally change the login shell. Git and SSH packages require review of local credentials and agents before opting in.

SSH agent routing uses one shared selector for SSH, Git signing, and new Zsh
shells. By default, local terminals use 1Password and ordinary SSH shells
retain their own forwarded agent. Install the helpers and migrate recognized
legacy rules with `python3 scripts/setup-ssh-agent --apply`.

On macOS, follow the [SSH agent guide](ssh/README.md#opt-in-to-machine-local-macos-keys)
to create and register a machine-local key, select the native provider, and
authorize Keychain access. The native provider uses the executing Mac's agent
even in remotely viewed persistent panes. Git connections and signing select
the agent for each operation; an existing shell's socket can be refreshed with
`export SSH_AUTH_SOCK="$(ssh-agent-pick)"`. Use `ssh-agent-doctor` to inspect the
active configuration, or `ssh-agent-run` to select an agent for one command.
Switch back with `python3 scripts/setup-ssh-agent --provider 1password --apply`.

## Shell history

Zsh keeps a shared, extended history file at `~/.zsh_history`; Atuin also records
commands with their timestamp, directory, host, exit status, and duration.
`.zshrc` initializes Atuin when it is installed. Install Atuin separately. On a
new machine, import the existing Zsh history once (if there is any):

```sh
atuin import zsh
```

To share encrypted Atuin history across machines, complete Atuin's optional account
setup with `atuin account login` (or `atuin account register`) and run `atuin sync`.

`scripts/history-review` writes a chronological, tab-separated export suitable for
reviewing repeated commands and command sequences. It writes to standard output by
default, so choose an appropriately protected destination:

```sh
./scripts/history-review 500 > recent-atuin-history.tsv
```

The columns are timestamp, exit status, duration, host, directory, and command. Pass
an output path as the second argument to have the script create a mode-0600 file.

## Herdr

After installing Herdr, link its configuration and task picker explicitly:

```sh
./bootstrap.sh --apply --packages herdr
```

Track GitHub plugins in `herdr/.config/herdr/plugin-sources.json`; local plugins
are discovered under `herdr/.config/herdr/plugins/`. After linking, run:

```sh
./scripts/setup-herdr-plugins          # preview
./scripts/setup-herdr-plugins --apply  # install missing plugins, link local plugins, reload
```

The apply step downloads and runs build hooks for missing GitHub plugins (the
palette needs Rust/Cargo). Existing GitHub registrations, including disabled
plugins, are preserved; local plugins are linked and enabled from this checkout. This is
separate from Stow, which only links files and does not register Herdr plugins.
The generated `~/.config/herdr/plugins.json` contains absolute paths and cached
metadata, so it stays machine-local. Plugins outside the list are left alone.
Existing GitHub plugins are not updated by setup; use `herdr plugin update`.

On each machine, enable the hooks for merge and rebase pulls:

```sh
./scripts/setup-git-hooks --apply # once per clone
```

The tracked Git hooks print a reminder when Herdr files or its setup scripts
change. On macOS they also apply the screenshot shortcuts. They never install
anything or prompt for input during a pull. After the
reminder, run `./scripts/update-herdr` to apply Stow links, register plugins, and
reload Herdr in one step. This can install missing GitHub plugins and run their
build hooks; already installed GitHub plugins still use `herdr plugin update`.
When the Herdr GUI is configured, it also copies tracked GUI mods into its local
mods directory, so synced keybindings can find newly added mods.
Run `./scripts/update-herdr` once on a fresh machine too, since cloning does not
run these hooks. If Stow reports conflicts for absolute symlinks to this checkout,
run `./scripts/update-herdr --force` to convert those links to relative links.
This preserves unrelated symlinks and existing files; those still require manual review.
Python bytecode caches are excluded from Stow.
When `desktop-theme` has saved a local selection and detached Herdr's config,
updates preserve that local file and Stow the rest of the package. Merge future
changes to `herdr/.config/herdr/config.toml` into the local copy manually.
Hook setup refuses to replace an existing custom hooks path or
bypass existing pull hooks. Disable these hooks with
`git config --local --unset core.hooksPath`.

Command+1–9 switches tabs. Control+Option+1–9 switches workspaces, and
Control+Option+J/K focuses the next/previous agent in the sidebar.
Command+[ hides or shows the Spaces and Agents sidebar completely.

Herdr's `cmd+p` shortcut opens `herdr-repo-tasks`, which uses jq and fzf
to select repository tasks. Machine-specific task definitions live in
`~/.config/herdr/repo-scripts.json`; otherwise it discovers Makefile targets and
npm scripts.

Run `herdr-wt-done` inside a linked worktree's Herdr space (or choose **Done
(teardown worktree)** from its repository tasks) to remove the worktree and close
the space. It finds the space that holds its terminal (else the one open on the
worktree's folder) and refuses unless that space's folder is the worktree. It
uses that repository's executable `scripts/worktree-rm.sh`, falling back to the
same repository's main checkout for older worktrees. Repositories without this
script use `git worktree remove`, which refuses dirty or locked worktrees; the
helper also refuses unsaved work and commits ahead of an upstream when one is
configured. Before removing either kind of worktree, it removes that checkout's
Docker Compose containers, volumes, and networks using their Compose labels. It
leaves other checkouts' stacks alone and refuses shared Compose projects or
Docker failures, even with `--force`, so a failed teardown keeps the worktree
available. `--force` overrides the dirty-worktree and unpushed-commit checks.
Main checkouts and mismatched spaces are refused. The space closes last, from a
detached `hc` worker, since closing it ends the terminal the helper runs in.

Install the Herdr command palette plugin after installing Herdr and the Brewfile
dependencies (Rust/Cargo is required to build it):

```sh
herdr plugin install ramarivera/herdr-palette
```

`prefix+space` opens the palette. Update it with
`herdr plugin update ramarivera.palette`.

Install the fuzzy tab, agent, workspace, and branch switcher with
`herdr plugin install jeffarese/herdr-bar`, then run
`herdr server reload-config`. Command+K opens it; `prefix+alt+k` is the fallback.
Ghostty translates Command+K to Ctrl+Alt+Shift+K for Herdr. Reload Ghostty's configuration after
linking this setting. The plugin automatically titles unnamed agent tabs;
start its watcher in an existing session with
`herdr plugin action invoke herdr-bar.start-titles`.

`herdr-agent <branch>` creates a git worktree at
`~/.herdr/worktrees/<repo>/<branch slug>` (where the app's worktree mod puts
them, e.g. `adam/SKY-123` → `adam-sky-123`), opens it as a Herdr app space named
after the branch, runs the repo's own setup in its first tab (a `worktree-setup`
just recipe, else an executable `scripts/worktree-setup.sh`), then starts a
coding agent there once setup succeeds; a failed setup or an exited agent leaves
the tab at a shell. New branches start from `--base`, else `origin/<branch>` if
it exists, else origin's default branch (`origin/*` bases are fetched first); an
existing local branch is checked out as is, and one already in a linked worktree
reuses that worktree and its space. An existing folder is never overwritten.
Choose the agent with `--agent claude|codex` and its model with `--model`;
`HERDR_AGENT` and `HERDR_MODEL` set the defaults. Give a first prompt with
`--prompt` or `--prompt-file`, or use a preset: `plan --ticket ID` or
`review --pr N` (Opus, `/pr-review N`); the prompt is passed as its own
argument, never through a shell. `--setup CMD` overrides the repo's setup,
`--no-setup` skips it, `--no-focus` keeps the current space in front, and
`--dry-run` prints the path, git command and tab argv without creating anything.
It works from a linked worktree too, branching from the main checkout, and from
any Herdr app terminal (it needs `herdr-app ls` to work).
Run `herdr-agent --help` for every option.

The Zsh `workon <TICKET-ID>` and `review <TICKET-ID>` helpers wrap it, and pass
any further options through (e.g. `workon ABC-1 --model sonnet`). `workon` uses
`${BRANCH_PREFIX:-adam}/<TICKET-ID>` with the `plan` preset; `review` finds the
ticket's PR with `gh`, fetches its branch, and uses the `review` preset. Both
require the Herdr app and `jq`; `review` also requires authenticated GitHub CLI
access.

## Lounge music in Herdr

The right side of Herdr's top tab bar shows a single line of lounge now-playing
status. Tabs stay at the top; no bottom split takes space from the work pane.
A background controller polls `groovenet-lounge-status` every two seconds and
writes only display text to a session-specific cache. Herdr reads that cache
once per second; stale text disappears if the controller stops.

**Command+Shift+M** (or **Command+Option+M**) opens the interactive player at full
size. Press it again to return to work. Its terminal stays alive in a background
**♫ Music** tab, preserving the player's state between openings. Switching
to another tab or workspace parks an open player. Closing its parked tab ends
the controller and UI; the next shortcut press starts it again.

`herdr-music` uses the machine-local `groovenet-lounge` and
`groovenet-lounge-status` aliases from `~/.zshrc.local` when present, including
their proxy and credentials. Without those aliases it runs the GrooveNet CLI
directly using its existing configuration/environment and the `lounge` remote
(override with `HERDR_MUSIC_REMOTE`). It does not add any 1Password calls.
Keep actual keys outside the tracked dotfiles. The interactive player has a
private PTY so hiding it doesn't stop its session. Only status text is cached.

Helpers resolve their Stow links and find siblings in the actual checkout,
including checkout paths with spaces; they do not assume the repo lives at
`~/.dotfiles`. Link all entry points on each machine with
`./bootstrap.sh --apply --packages herdr`. Restart an already-running music
controller once after updating these scripts so it loads the path fix.

After Stowing the Herdr package, register its focus hooks with
`herdr plugin link ~/.config/herdr/plugins/music-dock`. Run
`herdr-music-dock --dock` to start the background controller without opening the
full player. `herdr-music --status` performs an on-demand status read, and
`herdr-music --cached-status` reads the cached text without a network request.

Herdr GUI has a separate music strip and overlay, using the same
`herdr-music --status` / `--player` launchers and machine-local credentials.
With the Herdr helpers installed and the GUI running:

```sh
python3 scripts/setup-herdr-app-music          # preview
python3 scripts/setup-herdr-app-music --apply  # install; backs up GUI keys/layout
herdr-app check ~/.config/herdr-app/mods/music-dock
```

The installer clones the shown layout to `<name>-music`, then adds a now-playing
strip beside its existing tab bar. It merges **Cmd-Shift-M**, **Cmd-Option-M**,
**Ctrl-Option-Shift-M**, and **Ctrl-Option-Shift-N** to toggle the player.
Clicking the strip does the same. Conflicting bindings are refused. It honors
`HERDR_APP_HOME` / `--app-home`; rerun the installer on the music layout to update it.
The terminal setup and its focus hooks remain unchanged.

The committed `main-music` layout hides the status strip to leave room for tabs;
music shortcuts remain available. Show it with
`herdr-app do layout.show --id lounge-music`, or hide it again with
`herdr-app do layout.hide --id lounge-music`.
Shortcuts use `mod.open:music-dock`, which loads the player launcher on demand
even when the strip is hidden or the current layout does not contain it.

This machine's GrooveNet endpoint is `https://groovenet.home.arpa/api`.
The local Lounge aliases connect directly without the old localhost Tailscale
proxy. Endpoint settings and API keys remain machine-local.

The GUI polls status every two seconds, but starts the full GrooveNet TUI only
when you open it. Each opening replaces the previous app-owned UI terminal with
a fresh session so album art is loaded again. This restarts only the client;
the remote Lounge player and playback continue. The same shortcut or
the overlay's **Hide** button returns to work; Escape belongs to the player's
own controls. Switching work tabs/spaces hides the overlay. Closing the UI with
the player's quit command ends that terminal; opening it again starts a fresh
UI. Hiding never pauses playback. No play/pause/skip commands are sent during
installation or checks. The lounge stays local even when working in a remote
space, and the terminal stays outside your work tabs. Switch back to the
original layout to remove the strip from view.

## PR review dashboard

In Herdr, **Command+Shift+R** (or `herdr-review`) opens the persistent review
workspace. The dashboard uses the `adam-skysafe` GitHub login and shows SkySafe
PRs across repositories: reviews requested, previously reviewed PRs, changes
requested on your PRs, failing CI, approved PRs with passing CI, and all your open
PRs. Queues refresh every two minutes; use gh-dash's refresh keys for an immediate
update.

The **Cloud Needs Review** tab shows open, non-draft PRs in
`skysafe/skysafe-cloud` that require review, regardless of reviewer assignment,
sorted by latest update. It is available in the default and both review dashboards.

The **Previously Reviewed** queue keeps open PRs you reviewed visible even when
the author hasn't requested another review. It sorts by latest update; updates
can include comments and other activity, so this isn't an exact list of PRs
with new commits since your review.

Press **w** on a PR to open its worktree in Herdr. An existing workspace is
focused, a parked checkout is reopened, and a missing checkout is created from
the PR's fetched head. Existing local branches and dirty files are preserved;
a differing local HEAD is reported. Fork PRs use `review/pr-<number>` branches
to avoid confusing them with local branches of the same name. No agents or
repository setup scripts are started automatically.

Local repositories are found under `~/Projects/<repo>` or
`~/Projects/<owner>/<repo>` and verified against their origin remote. Override
the root with `HERDR_PROJECTS_DIR`, or invoke
`herdr-pr-open --repo OWNER/REPO --pr NUMBER --repo-path PATH` manually.
`--dry-run` prints the plan without changing worktrees; `--no-focus` keeps focus.
New checkouts live under `~/.herdr/worktrees/<owner>/<repo>/pr-<number>`.

Press **Ctrl+R** on a PR to open its checkout and start Claude Opus in a dedicated
review tab with `/pr-review <PR number>`—the same workflow as the `review SKY-…`
shell helper. A review agent is remembered per repository/PR: subsequent presses
reuse it, and a busy or blocked session is focused without sending another
prompt. Existing terminals and agents are left alone. **R** keeps gh-dash's
normal refresh behavior. The command-line equivalent is
`herdr-pr-open --repo OWNER/REPO --pr NUMBER --review`.

```sh
./bootstrap.sh --apply --packages herdr gh-dash
herdr plugin link "$HOME/.config/herdr/plugins/review"
herdr server reload-config
herdr-review
```

Reload Ghostty's configuration to release Command+Shift+R. The review workspace
is remembered by metadata, so renaming it (for example, to **Dashboard**) keeps
the shortcut working. It remains open while its dashboard/shell is running.
Close inactive task workspaces to keep herdr-bar focused on active work; their
checkouts remain available to reopen. `herdr-wt-done` is for final teardown and
also removes stack resources. The general `gh dash` configuration is unchanged;
this work queue uses the separate `~/.config/gh-dash/review.yml` configuration.
Both dashboards use the shared Catppuccin Mocha palette with mauve accents.

### GUI Review space

The GUI uses the same gh-dash queues in a persistent **Review** space, with a
separate launcher and config. The terminal version above stays unchanged.
After installing the `herdr` and `gh-dash` packages and the personal GUI Spaces
sidebar, run:

```sh
python3 scripts/setup-herdr-app-review          # preview
python3 scripts/setup-herdr-app-review --apply  # back up and install
herdr-gui-review                               # open/focus the GUI dashboard
```

**Cmd-Shift-R** opens or focuses the dashboard, including after renaming its
space. The shortcut works with the sidebar hidden. **w** on a PR reuses its
existing local checkout/GUI space or creates the missing worktree and space.
**Ctrl-R** opens the checkout and starts Claude Opus with `/pr-review NUMBER`
in a dedicated tab. Repeated Ctrl-R focuses any live review session without
sending another prompt, including idle, busy and blocked sessions. No agents
or setup scripts start when simply opening a checkout. If gh-dash or the agent
has exited back to a shell, the next action opens a fresh program tab in the
same space and leaves that shell alone. **R** retains normal gh-dash refresh.

The dashboard reads `~/.config/gh-dash/review-gui.yml`, uses the existing
`adam-skysafe` authentication, and refreshes queues every two minutes. It never
switches GitHub accounts automatically. The GUI launcher uses the same verified
local repository discovery and safe worktree planning as `herdr-pr-open`; local
branches, dirty files, and differing local commits are preserved. It doesn't
update an existing checkout to the latest PR head.

The zsh alias `ghdash` opens this GUI review configuration in the current
terminal. Run it inside the Herdr app to use **w** and **Ctrl-R** actions.

PR checkouts opened through the GUI review workflow get a `review #NUMBER`
subtitle in the personal Spaces sidebar. A collapsed parent shows how many
review worktrees are inside. Markers refresh within 15 seconds, survive space
renames, and apply only while that checkout remains on its recorded branch;
they identify local review work, not GitHub approval status. State lives in
`$HERDR_APP_HOME/data/dotfiles-review.json` (default GUI home). Existing tmux
workspaces and agents aren't adopted or altered.

The installer backs up GUI keys and both custom mods, links the new helper and
GUI gh-dash config, and merges Cmd-Shift-R. Existing keys, icon preferences,
folded groups, and the music strip are preserved. It honors `HERDR_APP_HOME`
and `--app-home`; rerun after editing the GUI Review code.
For a read-only plan, use:

```sh
herdr-gui-review --repo skysafe/skysafe-cloud --pr 3585 --dry-run
```

## Dev stack status

The read-only monitor counts localdev Compose projects by their container
labels and checkout paths. Link both packages and register the local plugin:

```sh
./bootstrap.sh --apply --packages herdr sketchybar
herdr plugin link "$HOME/.config/herdr/plugins/dev-stack-status"
herdr server reload-config
dev-stack-status --herdr
sketchybar --reload
```

Herdr's workspace rows show the running container count as `[17]`, `[0]` for
a checkout with no running containers, or `[?]` when Docker is unavailable.
Badges refresh on workspace/worktree events and Herdr startup. Use
`prefix+alt+d` to refresh immediately after a stack changes without switching
workspaces. Unrelated repositories get no badge.

A yellow `[R]` badge marks worktrees whose current branch is neither `main` nor
prefixed with `adam/`. The Linear titles plugin refreshes this badge alongside ticket titles;
`prefix+alt+l` refreshes it manually. Detached or unreadable branches are unmarked.

SketchyBar's **STACKS** item polls every ten seconds and counts projects with
at least one running container, including stacks outside open Herdr workspaces.
Click it for each project's running/total count. Docker being unavailable shows
`?`, rather than a misleading zero. Only the current Docker context is queried.
One-off Compose jobs are excluded. Counts describe existing containers, not an
HTTP readiness check or an expected service count from Compose YAML; host Vite
processes started by `make dev` are not included.

No containers or volumes are started, stopped, removed, or pruned. Python 3,
Docker CLI, and jq (for SketchyBar) are required. `dev-stack-status --json`
prints the same status from any terminal.

## Linear workspace titles

Herdr can show each ticket's Linear title beneath the workspace name. Install
and authenticate the `linear` CLI, then link and register the local plugin:

```sh
./bootstrap.sh --apply --packages herdr
herdr plugin link "$HOME/.config/herdr/plugins/linear-titles"
herdr server reload-config
herdr-linear-titles
```

The lookup checks the Git branch first, then the checkout directory name and
workspace label, recognizing IDs such as `adam/SKY-6712`, `adam-sky-6712`, and
`sky-6712-description`. Names without an ID get no title. Ticket lookups use
the worktree's Linear configuration and credentials, without loading `.env`.
Neither worktree names nor Linear issues are changed.

Titles refresh on workspace/worktree events and Herdr startup. Successful
lookups are cached for five minutes; failures retry after a minute and keep
the last known title. Press `prefix+alt+l` (or run `herdr-linear-titles --force`)
to bypass the cache. The cache contains titles only under
`~/.cache/herdr-linear-titles` (or `$XDG_CACHE_HOME/herdr-linear-titles`), scoped
by repository and ticket ID. DEV badges appear beside the workspace name,
with the Linear title underneath, keeping each entry to two rows.

## Worktree visor

Press `cmd+i` to open a popup for the focused pane's Git worktree, with
the workspace checkout as a fallback. It shows the Linear ticket's title,
status and description; the matching branch PR and review/check status;
GitHub Actions for the checkout's current commit; and dev-stack container status.

Linear is preferred when a ticket ID is detected and the lookup succeeds. If
Linear is missing, unauthenticated, unreachable, or no ticket is detected, the
visor falls back to GitHub Issues using the existing `gh` login. It first shows
issues linked to the matching PR with closing references such as `Fixes #123`
(including cross-repository links). Without linked issues, it looks for an issue
number in the branch, then the worktree directory: `issue-123-description`,
`gh-123`, `github-123`, or `123-description`, optionally under a user prefix.
It shows each issue's title, state, link, and body. Linear IDs such as `SKY-123`
are never treated as GitHub issue numbers. Without a reference, no issue is guessed.

```sh
./bootstrap.sh --apply --packages herdr
herdr plugin link "$HOME/.config/herdr/plugins/worktree-visor"
herdr server reload-config
```

App links come from allowlisted URL and port values in `docker/localdev/.env`
and the matching generated Caddy route under `~/.skysafe/proxy/conf.d` (or
`$SKYSAFE_CADDY_CONFD`). This includes the `.app.localhost` URL, API URL, and
configured OrbStack/direct address when present. Files are parsed as data;
setup scripts and `.env` files are never executed. A configured URL is not a
promise that its stack or Caddy is currently running.

Use Up/Down (or j/k) to select links, Enter to open them, Page Up/Down to scroll,
`r` to refresh, and Escape or `q` to close. The popup refreshes every 15 seconds
while open. It uses the existing `linear` and `gh` logins and is read-only.
Unpushed commits may have no Actions runs; PR-head checks are labeled separately
when the remote PR head differs from the local checkout.

For a noninteractive snapshot, run
`herdr-worktree-visor --json --cwd /path/to/worktree`. Python 3 with curses,
GitHub CLI and the `dev-stack-status` helper are required. Linear CLI is optional
when using GitHub Issues.

The Herdr GUI has a separate native visor in
`herdr-app/.config/herdr-app/mods/worktree-visor/`. It uses the same JSON
collector, leaving the terminal plugin, popup, and legacy Cmd-I binding intact.
After starting Herdr GUI once and installing the `herdr` helpers above, run:

```sh
python3 scripts/setup-herdr-app-visor          # preview
python3 scripts/setup-herdr-app-visor --apply  # install and merge GUI Cmd-I
herdr-app check ~/.config/herdr-app/mods/worktree-visor
```

The installer copies only the custom mod and merges Cmd-I into the existing
GUI `keys.json`; it backs up any previous mod and keys, preserves unrelated
settings, and refuses conflicting Cmd-I bindings. It honors `HERDR_APP_HOME`
or `--app-home`. Rerun it after editing the repository's mod files.
It does not install a whole GUI settings file or require linking a new Stow package.

In the GUI, Cmd-I toggles a dialog for the focused terminal's repo (the space's
folder is the fallback). Click a link or use Up/Down or j/k then Enter; R
refreshes and Escape or q closes. The dialog refreshes every 15 seconds while
open, uses the current theme, and shows ticket descriptions, PR checks, Actions,
dev-stack status, and app links. It runs the existing collector and CLIs with
their saved logins; no GitHub or Linear data is changed. For a remote space,
the same helper and dependencies must be installed and authenticated on that
machine; remote paths never fall back to a local repo. URLs open in your local
browser. Reopen the visor after switching repos to inspect a different checkout.

### GUI Spaces icons and metadata


`dotfiles-spaces` is a personal clone of the shipped Spaces mod. It adds optional
repo icons, Linear ticket subtitles, and read-only dev-stack container counts while
keeping machine grouping, worktree nesting, drag ordering, and the compact rail.
Click the disclosure/count beside a parent repo to collapse or expand its
worktrees. Fold state is remembered per repo and machine across restarts;
collapsing only hides sidebar rows. A parent stays highlighted when its active
worktree is hidden inside the group.
The terminal sidebar and its plugins are unchanged. With Herdr GUI running and
the `herdr` helpers installed:

```sh
python3 scripts/setup-herdr-app-spaces          # preview
python3 scripts/setup-herdr-app-spaces --apply  # back up and install
```

The installer connects the mod to your current personal layout (including
`main-music`), or clones a shipped layout first. It preserves keys, music,
sidebar sizing and your existing `icons.json`. It honors `HERDR_APP_HOME` and
`--app-home`. Rerun after changing the mod source.

The sidebar shows names without repo icons by default. To enable custom icons,
set `show_icons` to true in
`~/.config/herdr-app/mods/dotfiles-spaces/icons.json`:

```json
{
  "show_icons": true,
  "repos": [
    { "path": "~/Projects/skysafe-cloud", "icon": { "emoji": "☁️" } },
    { "path": "~/Projects/my-repo", "icon": { "svg": "mods/dotfiles-spaces/assets/my-repo.svg" } },
    { "path": "~/Projects/another-repo", "icon": { "image": "mods/dotfiles-spaces/assets/logo.png" } }
  ]
}
```

Paths match the repo's common Git directory, so worktrees inherit icons and
renaming a space keeps its icon. Non-repo folders can also match by folder path.
An optional `"machine": "name"` scopes a mapping to a remote machine; use its
absolute repo path. Asset paths are local to the GUI home; SVGs are tinted with
the theme foreground. Unmapped repos retain letter avatars. The compact rail
uses numbers when icons are hidden, with space names and titles in tooltips.

Icon edits appear within 15 seconds; invalid JSON retains the last valid map.
Linear titles use branch ticket IDs and the existing five-minute helper cache.
Subtitles truncate with the full title on hover. Docker is polled every 30
seconds: `[N]` counts running containers for that exact checkout, with unhealthy
containers in red, partial/starting stacks in amber, and a `?` when unavailable.
Hover for running/total counts. No containers are started or stopped. Metadata
is currently local only; remote spaces still get icons and normal Git info.

## Local overrides

Machine-specific config that shouldn't be committed goes in:

- `~/.zshrc.local` — sourced at the end of `.zshrc`
- `~/.gitconfig.local` — included before the machine signing profile and native provider overlay; opt in to the tracked Mini signing profile or set `commit.gpgsign`, `user.signingkey`, and `gpg.ssh.program = ~/.local/bin/git-ssh-sign`
- `~/.config/ssh-agent/provider.json`, `~/.ssh/provider.conf`, and `~/.config/git/agent-provider.gitconfig` — managed by `scripts/setup-ssh-agent`; native provider switching preserves the original SSH identities and Git signing settings for rollback
- `~/.ssh/config.local` — included before shared host entries; put machine-specific SSH settings and optional OrbStack/Colima includes there. Deployment agent exceptions load before the shared routing policy; avoid agent liveness probes in `Match exec`.
- `~/.bashrc.local` — sourced by the shared Bash config

GitHub account selection also belongs in `~/.ssh/config.local`. Set
`IdentitiesOnly yes` and an `IdentityFile` pointing to the desired public key. Use `Host github.com`
for the default account and a separate alias such as `github-saegey`
(`HostName github.com`, `User git`) for personal repositories. Repositories
whose remotes use that alias need the corresponding local host entry.

An `IdentityFile` ending in `.pub` is valid when the matching private key is
held by an SSH agent; public keys normally have mode `0644`. If SSH instead
warns that this file is an unprotected private key, check the effective
`IdentityAgent` with `ssh -G git@github.com` and verify that its socket is live.
A stale forwarded socket such as `~/.ssh/agent.sock` can cause this failure.
For the Mac mini and persistent Herdr panes, see the
[SSH agent guide](ssh/README.md). `ssh-agent-doctor` reports the shell, SSH,
and signing configuration. `ssh-agent-run local -- COMMAND` and
`ssh-agent-run forwarded --socket PATH -- COMMAND` select agents explicitly.

Supacode's live settings file (`~/.supacode/settings.json`) is deliberately local and is never symlinked or committed. It stores repository roots, per-repository scripts, pinned worktrees, and other machine-specific state.

`supacode/settings.shared.json` is the explicitly allowlisted set of shared global preferences. Apply it after installing Supacode (or after cloning these dotfiles):

```sh
./scripts/sync_supacode_settings.sh apply
```

To update the committed preferences from this machine, run the following and review the diff before committing. The script exports only keys already present in the shared template, so newly introduced local fields cannot be committed accidentally.

```sh
./scripts/sync_supacode_settings.sh export
```

## Docker runtimes

Kiri is the primary local container runtime. Install it with
`brew install --cask libracoder/kiri/kiri`, then run `kiri setup --use` to enable
its login agent and select the `kiri` Docker context. The Brewfile no longer
installs OrbStack.

- Docker, Compose, lazydocker, and the dev-stack helpers follow the selected
  context. Confirm with `docker context show`; select Kiri with `docker-kiri`
  or `docker-use kiri`. `dkiri` always targets Kiri for a single command.
- Keep builds context-aware with `kiri build-with docker`, and select the
  Kiri builder with `docker buildx use kiri` if an old builder
  is pinned to another engine.
- Kiri's socket is `~/.kiri/run/docker.sock`. For tools that use the standard
  `/var/run/docker.sock`, preview `./scripts/setup-kiri-socket`, then run
  `./scripts/setup-kiri-socket --apply` as your regular user and enter your
  administrator password. It installs the symlink and a LaunchDaemon that
  restores it after reboot. Alternatively configure that tool's `DOCKER_HOST`
  explicitly. Do not export a global
  `DOCKER_HOST` if you want context switching to keep working.
- Containers can use `<name>.kiri.localhost` without system DNS changes. Replace
  old `.orb.local` URLs in project-specific local settings when needed.
- Colima remains an optional fallback and does not start automatically.
  `colima-start` defaults to `--cpu 4 --memory 8 --disk 100` unless overridden
  by arguments or `COLIMA_CPU`, `COLIMA_MEMORY`, and `COLIMA_DISK` in
  `~/.zshrc.local`. `colima-stop` returns to Kiri only when Colima was selected.
  `docker-colima` and `dcol` select it globally or for a single command.
- `docker-use` rejects switches while `DOCKER_HOST` or `DOCKER_CONTEXT` is set.
- Each engine has separate containers, images, and volumes. Moving a context
  does not migrate data. The workstation migration intentionally discards old
  OrbStack development containers and volumes; recreate needed stacks from
  their Compose files and seed fresh databases.
- OrbStack remains installed but stopped on this workstation, with its
  remaining images and build cache retained. Login startup and automatic
  Docker context takeover are disabled.
- `scripts/kiri-cleanup` prunes unused Kiri images, stopped containers, networks,
  and build cache. `--if-below GB` limits it to low-space situations; `--volumes`
  additionally asks before deleting unused persistent data.
- Reload shell helpers with `source ~/.zshrc`, or open a new terminal.

## Notes

- Git SSH signing is opt-in per machine. Use the tracked Mini profile via `scripts/setup-ssh-agent --apply --signing-profile macM4mini`, or set `user.signingkey`, `commit.gpgsign` and `gpg.ssh.program = ~/.local/bin/git-ssh-sign` in `~/.gitconfig.local`. See [SSH agent setup](ssh/README.md).
- `~/.zshrc.local` is a good place for machine-specific PATH entries (gcloud, postgresql, etc.).

## License

MIT

### Stowed personal Herdr GUI configuration

Start the Herdr GUI once, then install the personal configuration:

```sh
./bootstrap.sh --packages herdr herdr-app gh-dash
./bootstrap.sh --apply --packages herdr herdr-app gh-dash
herdr-app do layout.switch --name main-music
```

On an existing machine, back up conflicting regular files before Stowing; never
use `--adopt` or overwrite them blindly. The `herdr-app` package owns personal
keys, settings, Catppuccin Frappe/Latte themes, the `main-music` layout and custom
mods. Mods are copied by bootstrap from the checkout because Herdr rejects
relative imports through Stow file symlinks; rerun bootstrap to deploy mod edits. Generated app files, shipped mods/layouts, layout click state, terminals,
credentials and window/session state remain machine-local. Use Stow for this
setup rather than rerunning the copy-based GUI installers, which can replace
links. Changes made in GUI Settings may also replace a settings link; check
`./bootstrap.sh --packages herdr-app` afterward and reconcile with the checkout.

The theme follows macOS appearance using the light/dark pair configured by
`desktop-theme`. The default `main-music` layout's UI follows the same pair.
`settings.json` leaves `appearance` unset; `main-music` also sets the generated
theme pair. `desktop-theme` regenerates both appearances.
On another computer, sync this checkout
and Stow `herdr-app` on the computer running the GUI; the remote terminal host's
appearance does not select the theme. macOS System Settings → Appearance
controls switching (choose Auto for automatic switching).

The optional `main-music-moon-sidebar` layout adds an **Always dark sidebar**
setting while the workspace follows the light/dark pair:

```sh
herdr-app do layout.switch --name main-music-moon-sidebar
# Return to the original layout:
herdr-app do layout.switch --name main-music
```

Click **Dark sidebar: On/Off** in its footer, or run **Toggle always dark sidebar**
from the command palette. It defaults to on and persists across restarts.
When off, the sidebar follows the workspace palette again without changing
layouts. The setting applies only to sidebar copies configured with
`sidebar_theme`; the original `main-music` layout continues to follow the workspace.

This uses personal `moon-agents` and `moon-chrome` clones plus the Spaces mod's
optional `sidebar_theme` prop, set to `dotfiles-desktop-dark`. Each sidebar mod
reads that theme's full resolved palette; without the prop it uses the active
workspace theme. The sidebar's blocks fill their container with the chosen palette.
The dark palette follows the selected desktop preset: Moon with Rosé Pine,
Mocha with Catppuccin, and so on.
The Agents sort popup inherits the sidebar palette; other app dialogs follow
the workspace. Herdr updates the shipped mods separately, so these clones may
need refreshing when upstream sidebar behavior changes.

Terminals and UI use Maple Mono NF at 13px with Option acting as Alt.
Cmd-[ toggles the sidebar; Ctrl-Option-1..9 selects spaces;
Ctrl-Option-J/K visits agents; Cmd-K (or Ctrl-Option-Shift-K) opens the personal
Spaces & agents switcher. It searches session titles, spaces, repos and branches,
puts agents needing attention first, and remembers recent destinations. Tab
cycles All/Agents/Spaces, arrows navigate, Enter focuses and Escape cancels.
The list scrolls without a result cap and follows the active desktop theme.
Install/update with `python3 scripts/setup-herdr-app-switcher --apply` (backups
and a native mod check happen before it replaces the stock Cmd-K binding).
Cmd-N opens sisimomo's Project Picker to focus or create a space for a Git repo
(Settings in the picker controls its scan folder and depth);
Cmd-Shift-J opens Attn next: tap to jump to an agent needing attention, or hold
Cmd-Shift and tap J/K to select an agent, then release Cmd to jump (Esc cancels).
Cmd-P opens repo tasks in a split at the focused terminal's directory. Cmd-I,
Cmd-Shift-R and the music shortcuts keep their GUI actions. Cmd-Shift-P opens the
native command palette. Legacy prefix sequences and plugin-only refresh actions
are not translated; the personal sidebar refreshes metadata automatically.
Transparency/blur, Ghostty cursor settings and its scrollback byte limit have
no documented matching GUI setting and are not copied.
