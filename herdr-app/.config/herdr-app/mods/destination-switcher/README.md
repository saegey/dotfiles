Spaces & agents is the personal Cmd-K destination switcher for Herdr's desktop
app. It opens on Agents by default; All and Spaces remain available through
Tab or a click. It lists every open space and live agent, including connected machines.
It uses the app's live model; it does not read conversation logs, create tabs,
resume agents, or submit prompts. Agent titles come from the reported terminal
title, a named pane, then a named tab. Numeric default names get a program and
tab-number fallback. If no meaningful title is reported, name the tab with F2
or the pane through Herdr to give it a searchable label.

Without a query, agents needing input come first, then finished agents, then
recent destinations. Recent history remembers selections made here and the
current destination each time the switcher opens. Other navigation is observed
on the next opening, without a permanent background watcher. History is kept
in the app's shared state under `dotfiles.destination-switcher.recent`, bounded
to 200 live destination keys; closed destinations are pruned on the next visit.
Typed queries match session title, pane/tab name, space, repo folder, branch,
machine, program and status. Each term must match; fuzzy matches are allowed.
Match quality leads the search order, with attention/recency breaking ties.

Use Up/Down or Ctrl-P/N to navigate, Page Up/Down for larger steps, Enter or a
click to focus, Escape to cancel. Tab/Shift-Tab cycles All, Agents and Spaces.
The native virtual list supports wheel/trackpad scrolling with no result cap.
Selection follows its destination key across live status changes and reorders.

Install from the dotfiles checkout:

    python3 scripts/setup-herdr-app-switcher          # preview
    python3 scripts/setup-herdr-app-switcher --apply  # back up, check, merge keys

The installer honors HERDR_APP_HOME, checks the installed mod before changing
keys, replaces only the stock picker bindings, and preserves Cmd-Shift-P for
Herdr's general commands. A custom binding conflict stops the install. It
doesn't change the sidebar, Project Picker (Cmd-N), or Attn next (Cmd-Shift-J).
Files are copied rather than linked because Herdr's import sandbox rejects
Stow file symlinks. `scripts/sync-herdr-app-mods` also updates this mod.

To restore the stock picker, bind Cmd-K and Ctrl-Option-Shift-K back to
`mod.open:picker`, or restore keys.json from the installer's printed backup.
Herdr's global Ctrl-Option-Shift-Escape reset remains available.
