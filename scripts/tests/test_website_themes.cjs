const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

test('website themes coexist, update, and are removed when disabled', async () => {
  const calls = [];
  const tabs = [
    {id: 1, url: 'https://app.slack.com/client/example'},
    {id: 2, url: 'https://linear.app/example'},
    {id: 3, url: 'https://github.com/saegey/dotfiles'},
    {id: 4, url: 'https://mail.google.com/mail/u/0/'},
    {id: 5, url: 'https://app.slack.com.example.org/'},
  ];
  const context = vm.createContext({URL, console, chrome: {
    tabs: {
      query: async ({url}) => {
        assert(url.includes('*://app.slack.com/*'));
        return tabs;
      },
      onUpdated: {addListener() {}},
      onRemoved: {addListener() {}},
    },
    scripting: {
      insertCSS: async args => calls.push({action: 'insert', ...args}),
      removeCSS: async args => calls.push({action: 'remove', ...args}),
    },
  }});
  vm.runInContext(fs.readFileSync(path.join(__dirname,
    '../../browser/extensions/website-themes.js'), 'utf8'), context);
  const update = async styles => {
    context.dotfilesWebsiteThemes(styles);
    await vm.runInContext('queue', context);
  };
  await update({slack: 'slack-light', linear: 'linear-light', github: 'github-light'});
  assert.deepEqual(calls.map(call => call.target.tabId), [1, 2, 3]);
  assert(calls.every(call => call.origin === 'USER'));
  await update({slack: 'slack-dark', linear: 'linear-light', github: 'github-light'});
  assert.deepEqual(calls.slice(3).map(call => [call.action, call.css]),
    [['remove', 'slack-light'], ['insert', 'slack-dark']]);
  await update({linear: 'linear-light', github: 'github-light'});
  assert.equal(calls.length, 6);
  assert.equal(calls[5].action, 'remove');
  assert.equal(calls[5].target.tabId, 1);
  assert.equal(calls[5].css, 'slack-dark');
});
