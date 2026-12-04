// Exercise the browser side without opening or modifying a Chrome profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '../..');
const ts = require(path.join(root, 'browser/extensions/.local/vimium-c/node_modules/typescript'));
const source = fs.readFileSync(path.join(root, 'browser/extensions/vimium-c-sync.ts'), 'utf8');
const output = ts.transpileModule(source, {compilerOptions: {module: ts.ModuleKind.CommonJS}}).outputText;
const cache = {vimSync: false, autoDarkMode: 2, grabBackFocus: false, keyMappings: '', userDefinedCss: ''};
let onMessage, onDisconnect, onChanged, onAlarm, reloaded = false, connections = 0;
const sent = [];
let slackStatus;
const port = {postMessage: value => sent.push(value),
  onMessage: {addListener: fn => onMessage = fn}, onDisconnect: {addListener: fn => onDisconnect = fn}};
const settings = {ready_: Promise.resolve(), set_(key, value) {cache[key] = value;}};
const api = {runtime: {connectNative() {connections++; return port;}, reload() {reloaded = true;}},
  storage: {onChanged: {addListener: fn => onChanged = fn}},
  alarms: {create() {}, onAlarm: {addListener: fn => onAlarm = fn}}};
vm.runInNewContext(output, {exports: {}, console: {warn() {}}, setTimeout, clearTimeout,
  dotfilesSlackStatus: async () => slackStatus,
  require(name) {return name === './settings' ? settings : name === './store' ? {settingsCache_: cache} : {browser_: api};}});
const delay = () => new Promise(resolve => setTimeout(resolve, 350));
(async () => {
  await delay();
  assert.equal(connections, 1);
  slackStatus = {tabs: 1, badge: '•'};
  onMessage({type: 'slack-status-request'});
  await delay();
  assert.equal(sent[0].type, 'slack-status');
  assert.equal(sent[0].status.badge, '•');
  sent.length = 0;
  const values = {vimSync: false, autoDarkMode: 2, keyMappings: 'unmapAll', userDefinedCss: 'dark theme'};
  onMessage({type: 'settings', revision: 'one', values});
  assert.equal(cache.userDefinedCss, 'dark theme');
  onChanged({}, 'local');
  await delay();
  assert.equal(sent.length, 0, 'Applying files must not export an echo');
  cache.userDefinedCss = 'edited on Mini';
  onChanged({}, 'local');
  await delay();
  assert.equal(sent.length, 1);
  assert.equal(sent[0].changes.userDefinedCss, 'edited on Mini');
  assert.equal(sent[0].revision, 'one');
  // A newer edit made before the native host acknowledges must survive.
  cache.userDefinedCss = 'edited again';
  onMessage({type: 'settings', revision: 'two', values: {...values, userDefinedCss: 'edited on Mini'}});
  assert.equal(cache.userDefinedCss, 'edited again');
  await delay();
  assert.equal(sent[1].changes.userDefinedCss, 'edited again');
  onMessage({type: 'error', message: 'stale revision'});
  onMessage({type: 'settings', revision: 'disk-wins', values});
  assert.equal(cache.userDefinedCss, 'dark theme');
  await delay();
  assert.equal(sent.length, 2, 'Rejected stale changes must not loop');
  onMessage({type: 'reload'});
  assert.equal(reloaded, true);
  onDisconnect();
  onAlarm({name: 'dotfiles-sync'});
  assert.equal(connections, 2);
  console.log('Bridge checks passed: live apply, no echo, export, in-flight edits, stale rejection, reload, reconnect.');
})().catch(error => {console.error(error); process.exitCode = 1;});
