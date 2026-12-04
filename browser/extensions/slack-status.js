// Return only unread state, never message text, workspace names or URLs.
function slackPageStatus() {
  const count = Number((document.title.match(/^\((\d+)\+?\)\s/) || [])[1]) || 0;
  return {
    count,
    unread: Boolean(document.querySelector(
      '.p-channel_sidebar__link--unread, .p-channel_sidebar__channel--unread')),
    icon: document.querySelector('link[rel~="icon"]')?.href || '',
  };
}

async function slackIconUnread(url) {
  // Slack renders its unread/attention dot into a data-URL favicon. Check its
  // upper-right corner for the grey unread or red attention dot. The normal
  // Slack logo only has cyan pixels here. No network requests are needed.
  if (!url.startsWith('data:image/png;base64,') || url.length > 100000) return false;
  let bitmap;
  try {
    bitmap = await createImageBitmap(await (await fetch(url)).blob());
    const canvas = new OffscreenCanvas(64, 64);
    const ctx = canvas.getContext('2d');
    ctx.drawImage(bitmap, 0, 0, 64, 64);
    const pixels = ctx.getImageData(38, 0, 26, 27).data;
    let dot = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      const [r, g, b, a] = pixels.slice(i, i + 4);
      const red = r > 150 && r > g * 1.4 && r > b * 1.4;
      const grey = r > 100 && Math.max(r, g, b) - Math.min(r, g, b) < 35;
      if (a > 180 && (red || grey)) dot++;
    }
    return dot > 25;
  } catch { return false; }
  finally { bitmap?.close(); }
}

globalThis.dotfilesSlackStatus = async () => {
  const tabs = await chrome.tabs.query({url: 'https://app.slack.com/*'});
  const workspaces = new Map();
  for (const tab of tabs) {
    const workspace = new URL(tab.url).pathname.match(/^\/client\/([^/]+)/)?.[1] || 'other';
    let status = {count: Number((tab.title?.match(/^\((\d+)\+?\)\s/) || [])[1]) || 0,
      unread: false, icon: tab.favIconUrl || ''};
    try {
      const [result] = await chrome.scripting.executeScript({target: {tabId: tab.id}, func: slackPageStatus});
      if (result?.result) status = result.result;
    } catch { /* Closed, discarded or loading tabs can still expose a favicon. */ }
    const previous = workspaces.get(workspace) || {count: 0, unread: false};
    workspaces.set(workspace, {
      count: Math.max(previous.count, status.count),
      unread: previous.unread || status.unread || await slackIconUnread(status.icon),
    });
  }
  const statuses = Array.from(workspaces.values());
  const count = statuses.reduce((total, status) => total + status.count, 0);
  return {tabs: tabs.length, badge: count ? String(count) : statuses.some(status => status.unread) ? '•' : ''};
};
