const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

function fixture() {
  let tabs = [], pixels = new Uint8ClampedArray(26 * 27 * 4);
  const context = vm.createContext({URL, console,
    document: {title: '', querySelector: () => null},
    fetch: async () => ({blob: async () => ({})}),
    createImageBitmap: async () => ({close() {}}),
    OffscreenCanvas: class {
      getContext() { return {drawImage() {}, getImageData: () => ({data: pixels})}; }
    },
    chrome: {
      tabs: {query: async () => tabs},
      scripting: {executeScript: async ({target}) => {
        const tab = tabs.find(tab => tab.id === target.tabId);
        if (tab.discarded) throw Error('discarded');
        return [{result: tab.status}];
      }},
    },
  });
  vm.runInContext(fs.readFileSync(path.join(__dirname, '../../browser/extensions/slack-status.js'), 'utf8'), context);
  return {context, setTabs: value => tabs = value, setPixels: value => pixels.fill(0).set(value)};
}

test('Slack badges deduplicate workspace tabs and clear when tabs close', async () => {
  const {context, setTabs} = fixture();
  const tab = (id, workspace, count, unread) => ({id,
    url: `https://app.slack.com/client/${workspace}/channel`, status: {count, unread, icon: ''}});
  setTabs([tab(1, 'T1', 3, true), tab(2, 'T1', 3, true), tab(3, 'T2', 2, true)]);
  assert.equal((await context.dotfilesSlackStatus()).badge, '5');
  setTabs([tab(1, 'T1', 0, true)]);
  assert.equal((await context.dotfilesSlackStatus()).badge, '•');
  setTabs([tab(1, 'T1', 0, false)]);
  assert.equal((await context.dotfilesSlackStatus()).badge, '');
  setTabs([]);
  assert.equal((await context.dotfilesSlackStatus()).tabs, 0);
  assert.equal((await context.dotfilesSlackStatus()).badge, '');
});

test('favicon distinguishes normal cyan from grey and red notification dots', async () => {
  const {context, setPixels} = fixture();
  const color = rgba => new Uint8ClampedArray(Array.from({length: 30}, () => rgba).flat());
  const icon = 'data:image/png;base64,test';
  setPixels(color([54, 197, 240, 255]));
  assert.equal(await context.slackIconUnread(icon), false);
  setPixels(color([210, 210, 210, 255]));
  assert.equal(await context.slackIconUnread(icon), true);
  setPixels(color([224, 30, 90, 255]));
  assert.equal(await context.slackIconUnread(icon), true);
  assert.equal(await context.slackIconUnread('https://example.org/icon.png'), false);
});

test('discarded tabs retain a title count and page status reads no message content', async () => {
  const {context, setTabs} = fixture();
  setTabs([{id: 1, url: 'https://app.slack.com/client/T1/', title: '(4) Slack', discarded: true}]);
  assert.equal((await context.dotfilesSlackStatus()).badge, '4');
  context.document.title = '(2) Channel - Workspace - Slack';
  assert.equal(context.slackPageStatus().count, 2);
  context.document.title = 'Channel - Workspace - Slack';
  assert.equal(context.slackPageStatus().unread, false);
});
