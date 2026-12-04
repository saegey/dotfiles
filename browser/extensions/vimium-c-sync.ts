// Compiled into our unpacked build; use upstream setters so live update hooks run.
import * as settings_ from "./settings"
import { settingsCache_, restoreSettings_ } from "./store"
import { browser_ } from "./browser"

interface DotfilesPort {
  postMessage(message: unknown): void;
  onMessage: { addListener(callback: (message: DotfilesMessage) => void): void };
  onDisconnect: { addListener(callback: () => void): void };
}
interface DotfilesMessage {
  type: string;
  revision?: string;
  values?: { [key: string]: unknown };
  message?: string;
  styles?: { [key: string]: string };
}
const api = browser_ as unknown as {
  runtime: { connectNative(name: string): DotfilesPort; reload(): void; lastError?: unknown };
  storage: { onChanged: { addListener(callback: (_changes: unknown, area: string) => void): void } };
  alarms: { create(name: string, options: { periodInMinutes: number }): void;
    onAlarm: { addListener(callback: (alarm: { name: string }) => void): void } };
}
let port: DotfilesPort | null = null
let revision = "", baseline: { [key: string]: unknown } = {}, timer = 0, applying = false, sending = false
let inFlight: { [key: string]: unknown } = {}
const stable = (value: unknown): string => JSON.stringify(value, (_key, item) => {
  if (item && typeof item === "object" && !Array.isArray(item)) {
    const sorted: { [key: string]: unknown } = {}
    for (const key of Object.keys(item).sort()) { sorted[key] = item[key] }
    return sorted
  }
  return item
})
const copy = (value: unknown): unknown => JSON.parse(JSON.stringify(value))
const managed = ["vimSync", "autoDarkMode", "grabBackFocus", "keyMappings", "vomnibarOptions", "userDefinedCss"]

function exportChanges(): void {
  timer = 0
  if (!port || !revision || applying || sending) { return }
  const changes: { [key: string]: unknown } = {}
  for (const key of Object.keys(baseline)) {
    const value = settingsCache_[key as keyof SettingsNS.SettingsWithDefaults]
    if (stable(value) !== stable(baseline[key])) { changes[key] = copy(value) }
  }
  if (Object.keys(changes).length) {
    inFlight = {}
    for (const key of Object.keys(baseline)) {
      inFlight[key] = copy(settingsCache_[key as keyof SettingsNS.SettingsWithDefaults])
    }
    sending = true
    port.postMessage({ type: "export", revision, changes })
  }
}
function connect(): void {
  if (port) { return }
  try {
    const active = port = api.runtime.connectNative("com.dotfiles.vimium_c")
    active.onMessage.addListener((message): void => {
      if (message.type === "slack-status-request") {
        const receiver = (globalThis as unknown as {
          dotfilesSlackStatus?: () => Promise<unknown>
        }).dotfilesSlackStatus
        if (receiver) {
          void receiver().then(status => {
            if (port === active) { active.postMessage({type: "slack-status", status}) }
          }).catch(error => console.warn("Dotfiles Slack status:", error))
        }
        return
      }
      if (message.type === "themes" && message.styles) {
        const receiver = (globalThis as unknown as {
          dotfilesWebsiteThemes?: (styles: { [key: string]: string }) => void
        }).dotfilesWebsiteThemes
        if (receiver) { receiver(message.styles) }
        return
      }
      if (message.type === "reload") { api.runtime.reload(); return }
      if (message.type === "error") {
        console.warn("Dotfiles Vimium C sync:", message.message)
        sending = false
        return
      }
      if (message.type !== "settings" || !message.values || !message.revision) { return }
      applying = true
      try {
        const values = message.values
        // Keep edits made in Options while the previous save was in flight.
        const newer: { [key: string]: unknown } = {}
        if (sending) {
          for (const key of Object.keys(inFlight)) {
            const current = settingsCache_[key as keyof SettingsNS.SettingsWithDefaults]
            if (stable(current) !== stable(inFlight[key])) { newer[key] = copy(current) }
          }
        }
        // Disable Google sync before applying the remaining dotfiles preferences.
        for (const key of managed) {
          if (!(key in values)) { continue }
          if (stable(settingsCache_[key as keyof SettingsNS.SettingsWithDefaults]) !== stable(values[key])) {
            settings_.set_(key as keyof SettingsNS.SettingsWithDefaults, values[key] as never)
          }
        }
        baseline = {}
        for (const key of managed) {
          if (key in values) { baseline[key] = copy(settingsCache_[key as keyof SettingsNS.SettingsWithDefaults]) }
        }
        revision = message.revision
        sending = false
        for (const key of Object.keys(newer)) {
          settings_.set_(key as keyof SettingsNS.SettingsWithDefaults, newer[key] as never)
        }
        clearTimeout(timer)
        timer = setTimeout(exportChanges, 300)
      } finally { applying = false }
    })
    active.onDisconnect.addListener((): void => {
      void api.runtime.lastError
      port = null
      revision = ""
      sending = false
      console.warn("Dotfiles sync disconnected; run scripts/vimium-c-native-host --install if needed.")
    })
  } catch (error) { port = null; console.warn("Dotfiles sync:", error) }
}
api.storage.onChanged.addListener((_changes, area): void => {
  if (area === "local" && !applying) {
    clearTimeout(timer)
    timer = setTimeout(exportChanges, 300)
  }
})
api.alarms.onAlarm.addListener((alarm): void => {
  if (alarm.name === "dotfiles-sync") { connect(); exportChanges() }
})
void settings_.ready_.then(async (): Promise<void> => {
  if (restoreSettings_) { await restoreSettings_ }
  api.alarms.create("dotfiles-sync", { periodInMinutes: 1 })
  connect()
})
