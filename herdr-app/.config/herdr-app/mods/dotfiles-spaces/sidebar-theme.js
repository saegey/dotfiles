// Herdr persists shared state and redraws every mod when this setting changes.
import { theme, themes, props, shared, setShared } from "herdr";

const SETTING = "dotfiles.sidebar.always-dark";

export const alwaysDarkSidebar = () => shared(SETTING) !== false;
export const toggleDarkSidebar = () => setShared(SETTING, !alwaysDarkSidebar());

export function sidebarTheme() {
  const name = props()?.sidebar_theme;
  return (name && alwaysDarkSidebar() && themes().find(t => t.name === name)?.colors) || theme();
}
