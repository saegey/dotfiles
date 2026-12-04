import {test} from 'node:test';
import assert from 'node:assert/strict';
import {destinations, search, remember, selection, actionFor} from '../../herdr-app/.config/herdr-app/mods/destination-switcher/model.js';

const spaces = [
  {id: 's1', name: 'Cloud', folder: '/code/cloud', branch: 'feature/login', machine: null},
  {id: 'remote/s1', name: 'Cloud', folder: '/srv/cloud', branch: 'fix/queue', machine: 'remote'},
];
const agent = (address, overrides = {}) => ({address, space: 's1', tab: 't1', tab_index: 1,
  tab_name: '1', title: '', status: 'idle', program: {name: 'Claude Code', key: 'claude'},
  app: 'claude-code', ...overrides});

test('session titles lead; renamed pane/tab are fallbacks; numeric tabs are never bare titles', () => {
  const rows = destinations(spaces, [
    agent('t1', {title: 'Fix authentication', tab_name: '1'}),
    agent('t2', {title: 'Claude Code', pane_name: 'Review auth', tab_name: '2'}),
    agent('t3', {title: '✳ Claude Code', tab_name: 'Deployment'}),
    agent('t4', {tab_index: 4, tab_name: '4'}),
  ]).filter(row => row.kind === 'agent');
  assert.deepEqual(rows.map(row => row.title), ['Fix authentication', 'Review auth', 'Deployment', 'Claude Code · tab 4']);
  assert(rows[0].subtitle.includes('Cloud'));
  assert(rows[0].subtitle.includes('feature/login'));
});

test('blocked and finished agents lead, then recents; space aggregate statuses do not duplicate attention', () => {
  const rows = destinations([{...spaces[0], status: 'blocked'}], [
    agent('idle'), agent('done', {status: 'done'}), agent('blocked', {status: 'blocked'}), agent('working', {status: 'working'}),
  ]);
  const sorted = search(rows, '', 'all', ['agent:working', 'space:s1']);
  assert.deepEqual(sorted.map(row => row.key), ['agent:blocked', 'agent:done', 'agent:working', 'space:s1', 'agent:idle']);
});

test('fuzzy search combines terms across title, branch, space, machine, and program', () => {
  const rows = destinations(spaces, [agent('one', {title: 'Repair authentication'}),
    agent('remote/t1', {space: 'remote/s1', title: 'Queue worker'})]);
  assert.equal(search(rows, 'rpr auth login claude', 'agent')[0].key, 'agent:one');
  assert.equal(search(rows, 'remote queue', 'agent')[0].key, 'agent:remote/t1');
  assert.equal(search(rows, 'not-present-anywhere').length, 0);
  assert(search(rows, '', 'space').every(row => row.kind === 'space'));
  assert.equal(search(rows, '', 'agent').length, 2);
});

test('a direct title match outranks an attention result that matches only metadata', () => {
  const rows = destinations(spaces, [agent('blocked', {status: 'blocked', title: 'Unrelated task'}),
    agent('title', {title: 'Cloud'})]);
  assert.equal(search(rows, 'cloud', 'agent')[0].key, 'agent:title');
});

test('remote IDs remain opaque, duplicate agents and stale references are excluded', () => {
  const remote = agent('remote/t1', {space: 'remote/s1', title: 'Remote job'});
  const rows = destinations(spaces, [remote, remote, agent('gone', {space: 'closed'})]);
  const result = rows.find(row => row.kind === 'agent');
  assert.equal(rows.length, 3);
  assert.deepEqual(actionFor(result), ['agent.focus', {terminal: 'remote/t1'}]);
  assert.deepEqual(actionFor(rows[1]), ['space.select', {id: 'remote/s1'}]);
});

test('selection follows its stable key as live attention ordering changes or rows close', () => {
  const rows = [{key: 'agent:other'}, {key: 'agent:selected'}];
  assert.equal(selection(rows, 'agent:selected', 0), 1);
  assert.equal(selection(rows.slice(0, 1), 'agent:selected', 1), 0);
  assert.equal(selection([], 'agent:selected', 8), 0);
});

test('MRU is bounded, unique, sanitizes stored state, and removes closed destinations', () => {
  assert.deepEqual(remember(['agent:old', 'agent:new', 2], 'agent:new', ['agent:new']), ['agent:new']);
  assert.deepEqual(remember(null, 'space:s1'), ['space:s1']);
  assert.equal(remember(Array.from({length: 300}, (_, i) => `agent:${i}`), 'space:s1').length, 200);
});

test('the full list stays searchable without an eight/twenty-five-result cap', () => {
  const rows = destinations(spaces, Array.from({length: 120}, (_, i) => agent(`t${i}`, {title: `Session ${i}`})));
  assert.equal(search(rows, '', 'agent').length, 120);
  assert.equal(search(rows, 'session 119', 'agent')[0].key, 'agent:t119');
});
