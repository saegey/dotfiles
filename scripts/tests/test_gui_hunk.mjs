import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, writeFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {REVIEWS, reviewTab} from '../../herdr-app/.config/herdr-app/mods/hunk-menu/model.js';

test('local main and origin/main stay distinct on a diverged branch; every mode keeps its worktree and machine', async () => {
  const root = mkdtempSync(join(tmpdir(), 'herdr-hunk-'));
  const git = (...args) => execFileSync('git', args, {cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']}).trim();
  const commit = (name, text) => {
    writeFileSync(join(root, name), text);
    git('add', '--', name);
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false', 'commit', '-m', name);
    return git('rev-parse', 'HEAD');
  };
  try {
    git('init', '-b', 'main');
    const ancestor = commit('base', 'base\n');
    git('checkout', '-b', 'feature');
    const head = commit('feature', 'feature\n');
    git('checkout', 'main');
    const mainTip = commit('main-change', 'main\n');
    git('checkout', 'feature');
    git('update-ref', 'refs/remotes/origin/main', ancestor);
    writeFileSync(join(root, 'feature'), 'staged\n');
    git('add', 'feature');
    writeFileSync(join(root, 'feature'), 'unstaged\n');
    const before = git('status', '--porcelain');
    const space = {id: 'remote/space', folder: root, machine: 'remote'};
    const calls = [];
    const exec = async (command, args, options) => {
      calls.push({command, args, options});
      if (command === 'bash') return {code: 0, stdout: '/bin/hunk\n'};
      try { return {code: 0, stdout: git(...args)}; }
      catch { return {code: 1, stdout: '', stderr: 'Git failed'}; }
    };
    const tabs = Object.fromEntries(await Promise.all(REVIEWS.map(async row => [row.id, await reviewTab(exec, space, row.id)])));
    assert.equal(tabs.main.argv.at(-1), mainTip);
    assert.equal(tabs.origin.argv.at(-1), ancestor);
    assert.deepEqual(tabs.staged.argv.slice(4), ['diff', '--staged']);
    assert.deepEqual(tabs.uncommitted.argv.slice(4), ['diff', 'HEAD']);
    assert.deepEqual(tabs.latest.argv.slice(4), ['show', 'HEAD']);
    assert(tabs.unstaged.argv[2].includes('git --no-pager diff --no-ext-diff --no-color | hunk patch -'));
    assert(!tabs.main.argv[2].includes(mainTip));
    assert(Object.values(tabs).every(tab => tab.space === space.id && tab.folder === root));
    assert(calls.every(c => c.options.cwd === root && c.options.on === 'remote'));
    assert.equal(git('rev-parse', 'HEAD'), head);
    assert.equal(git('status', '--porcelain'), before);
    git('update-ref', '-d', 'refs/heads/main');
    await assert.rejects(reviewTab(exec, space, 'main'), /Local main does not exist/);
    assert.equal((await reviewTab(exec, space, 'origin')).argv.at(-1), ancestor);
  } finally { rmSync(root, {recursive: true, force: true}); }
});

test('invalid repo, missing hunk, unknown modes, and invalid commits fail before opening a tab', async () => {
  const space = {folder: '/worktree', machine: 'remote'};
  await assert.rejects(reviewTab(async () => ({code: 1}), space, 'staged'), /not inside a Git/);
  await assert.rejects(reviewTab(async command => ({code: command === 'git' ? 0 : 1}), space, 'staged'), /not installed on remote/);
  await assert.rejects(reviewTab(async () => ({code: 0, stdout: 'HEAD; touch bad'}), space, 'main'), /invalid comparison/);
  await assert.rejects(reviewTab(async () => {throw Error('must not run');}, space, 'bogus'), /Unknown review/);
});
