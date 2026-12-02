const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const calls = [];
let updated, removed;
const context = {URL, console, chrome: {
  scripting: {
    async insertCSS(args) {calls.push(['insert', args]);},
    async removeCSS(args) {calls.push(['remove', args]);}
  },
  tabs: {
    async query() {return [{id: 1, url: 'https://github.com/test'}, {id: 2, url: 'https://example.com/'}];},
    onUpdated: {addListener(fn) {updated = fn;}},
    onRemoved: {addListener(fn) {removed = fn;}}
  }
}};
vm.createContext(context);
vm.runInContext(fs.readFileSync('browser/extensions/website-themes.js', 'utf8'), context);
const settle = () => new Promise(resolve => setImmediate(resolve));
(async () => {
  context.dotfilesWebsiteThemes({github: 'light and dark CSS'});
  await settle();
  assert.equal(calls.length, 1);
  assert.equal(calls[0][1].origin, 'USER');
  context.dotfilesWebsiteThemes({github: 'new CSS'});
  await settle();
  assert.deepEqual(calls.map(call => call[0]), ['insert', 'remove', 'insert']);
  assert.equal(calls[1][1].css, 'light and dark CSS');
  updated(1, {status: 'loading'}, {url: 'https://github.com/other'});
  updated(1, {status: 'complete'}, {url: 'https://github.com/other'});
  await settle();
  assert.equal(calls.at(-1)[0], 'insert');
  assert.equal(calls.length, 4);
  context.dotfilesWebsiteThemes({});
  await settle();
  assert.equal(calls.at(-1)[0], 'remove');
  removed(1);
  console.log('Website bridge passed: scoped injection, replacement, navigation.');
})().catch(error => {console.error(error); process.exitCode = 1;});
