// Loaded by the Vimium C worker. A native message contains CSS, never executable code.
let styles = {}, queue = Promise.resolve();
const applied = new Map();
const domains = {github: 'github.com', linear: 'linear.app', slack: 'app.slack.com', gmail: 'mail.google.com', groovenet: 'groovenet.home.arpa'};
async function update(tabId, url, navigated = false) {
  const site = Object.keys(domains).find(key => {
    try { return new URL(url).hostname === domains[key]; } catch { return false; }
  });
  const css = styles[site];
  const previous = navigated ? null : applied.get(tabId);
  if (previous === css) return;
  try {
    if (previous) await chrome.scripting.removeCSS({target: {tabId}, css: previous, origin: 'USER'});
    if (!css) { applied.delete(tabId); return; }
    await chrome.scripting.insertCSS({target: {tabId}, css, origin: 'USER'});
    applied.set(tabId, css);
  } catch { applied.delete(tabId); } // A tab may close or navigate while updating.
}
globalThis.dotfilesWebsiteThemes = next => {
  queue = queue.then(async () => {
    styles = next;
    for (const tab of await chrome.tabs.query({url: Object.values(domains).map(host => `*://${host}/*`)})) {
      await update(tab.id, tab.url);
    }
  }).catch(error => console.warn('Dotfiles website themes:', error));
};
chrome.tabs.onUpdated.addListener((id, change, tab) => {
  if (change.status === 'loading') {
    applied.delete(id);
  }
  if (change.status === 'complete') {
    queue = queue.then(() => update(id, tab.url));
  }
});
chrome.tabs.onRemoved.addListener(id => applied.delete(id));
