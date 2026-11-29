import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const mods = ['dotfiles-spaces', 'moon-agents', 'moon-chrome'];
function load(name, state, { configured = true, available = true } = {}) {
  const light = { chrome: '#fffaf3', foreground: '#464261' };
  const dark = { chrome: '#2a273f', foreground: '#e0def4' };
  const path = new URL(`../../herdr-app/.config/herdr-app/mods/${name}/sidebar-theme.js`, import.meta.url);
  const code = readFileSync(path, 'utf8').replace(/^import .*;$/m, '').replace(/^export /gm, '');
  const api = runInNewContext(code + '\n({ sidebarTheme, alwaysDarkSidebar, toggleDarkSidebar })', {
    theme: () => light,
    themes: () => available ? [{ name: 'dotfiles-desktop-dark', colors: dark }] : [],
    props: () => configured ? { sidebar_theme: 'dotfiles-desktop-dark' } : {},
    shared: key => state.get(key),
    setShared: (key, value) => state.set(key, value),
  });
  return { ...api, light, dark };
}

test('one saved toggle switches every sidebar copy and survives module reload', () => {
  const state = new Map();
  const copies = mods.map(name => load(name, state));
  for (const copy of copies) assert.equal(copy.sidebarTheme(), copy.dark);
  copies[2].toggleDarkSidebar();
  for (const copy of copies) {
    assert.equal(copy.alwaysDarkSidebar(), false);
    assert.equal(copy.sidebarTheme(), copy.light);
  }
  const reloaded = load('moon-chrome', state);
  assert.equal(reloaded.sidebarTheme(), reloaded.light);
  reloaded.toggleDarkSidebar();
  for (const copy of copies) assert.equal(copy.sidebarTheme(), copy.dark);
});

test('ordinary layouts and missing custom themes keep the active workspace palette', () => {
  for (const mod of mods) {
    for (const options of [{ configured: false }, { available: false }]) {
      const copy = load(mod, new Map(), options);
      assert.equal(copy.sidebarTheme(), copy.light);
    }
  }
});
