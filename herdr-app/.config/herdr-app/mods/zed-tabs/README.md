# Zed and Hunk tabs

Personal copy of Herdr's `tabs` mod. Zed opens the active space locally or
through its saved SSH destination. Hunk opens the `hunk-menu` chooser, also
available with **Cmd+Shift+G**, then opens a review tab in the same space on
its own machine.

Choose local main, unstaged tracked changes, staged changes, all uncommitted
changes, origin/main, or the latest commit. Local main is first and refers
strictly to `refs/heads/main`; origin/main uses `refs/remotes/origin/main`.
Neither fetches nor silently falls back to the other. Missing refs or Hunk
show an error in the menu. Navigate with arrows/J/K and Enter, or press 1–6.

Install into the active personal layout (with backup and validation):

```sh
python3 scripts/setup-herdr-app-zed --apply
```

Shipped Herdr mods are left intact. The personal layout uses `zed-tabs` and
omits the Files/Changes side panel.
