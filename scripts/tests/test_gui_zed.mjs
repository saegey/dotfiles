import {test} from 'node:test';
import assert from 'node:assert/strict';
import {zedTarget} from '../../herdr-app/.config/herdr-app/mods/zed-tabs/model.js';

test('local folders and home remain local, preserving spaces and punctuation', () => {
  assert.equal(zedTarget({folder: '/code/my project/#1', machine: null}), '/code/my project/#1');
  assert.equal(zedTarget({folder: '~/code', machine: null}, [], '/Users/me'), '/Users/me/code');
  assert.equal(zedTarget({folder: '', machine: null}, [], '/Users/me'), '/Users/me');
});

test('remote spaces use the saved SSH target rather than their display label', () => {
  const machines = [{name: 'mini', host: 'wrong-host', target: 'me@ssh-alias:2222'}];
  assert.equal(zedTarget({folder: '/worktrees/fix #1/中文', machine: 'mini'}, machines),
    'ssh://me@ssh-alias:2222/worktrees/fix%20%231/%E4%B8%AD%E6%96%87');
  assert.equal(zedTarget({folder: '~/code', machine: 'mini'}, machines), 'ssh://me@ssh-alias:2222/~/code');
});

test('unknown remote machines and invalid folders fail rather than opening locally', () => {
  assert.throws(() => zedTarget({folder: '/code', machine: 'gone'}), /No SSH destination/);
  assert.throws(() => zedTarget({folder: 'relative', machine: null}), /absolute/);
  assert.throws(() => zedTarget({folder: '/code\nother', machine: null}), /Invalid/);
});
