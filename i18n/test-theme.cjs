const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const script = fs.readFileSync(__dirname + '/theme.js', 'utf8');
const key = 'serviam.appearance';

function load({systemDark = false, storage = new Map(), blocked = false} = {}) {
  const root = {dataset: {}};
  const meta = {};
  const events = {};
  const select = {value: '', parentElement: {hidden: true}, addEventListener: (name, fn) => { events[name] = fn }};
  const media = {matches: systemDark, addEventListener: (name, fn) => { events['media-' + name] = fn }};
  function op(fn) { if (blocked) throw Error('Storage denied'); return fn(); }
  vm.runInNewContext(script, {
    document: {documentElement: root, querySelector: () => meta, getElementById: () => select,
      addEventListener: (name, fn) => { events[name] = fn }},
    window: {matchMedia: () => media, addEventListener: (name, fn) => { events[name] = fn }},
    localStorage: {getItem: k => op(() => storage.get(k)), setItem: (k,v) => op(() => storage.set(k,v)),
      removeItem: k => op(() => storage.delete(k))},
  });
  assert.equal(select.parentElement.hidden, true);
  events.DOMContentLoaded();
  assert.equal(select.parentElement.hidden, false);
  return {root, meta, select, setMode(mode) { select.value = mode; events.change(); },
    setSystem(dark) { media.matches = dark; events['media-change'](); },
    storageChange() { events.storage({key}); }};
}

const saved = new Map();
const t = load({storage: saved});
assert.equal(t.select.value, 'system');
assert.equal(t.meta.content, '#F6F2EB');
t.setSystem(true);
assert.equal(t.meta.content, '#12181F');
assert.equal(t.root.dataset.theme, undefined);
t.setMode('light');
assert.equal(t.root.dataset.theme, 'light');
assert.equal(t.meta.content, '#F6F2EB');
assert.equal(saved.get(key), 'light');
const again = load({systemDark: true, storage: saved});
assert.equal(again.select.value, 'light');
assert.equal(again.root.dataset.theme, 'light');
again.setMode('dark');
again.setSystem(false);
assert.equal(again.meta.content, '#12181F');
assert.equal(again.root.dataset.theme, 'dark');
t.storageChange();
assert.equal(t.root.dataset.theme, 'dark');
again.setMode('system');
assert.equal(again.root.dataset.theme, undefined);
assert.equal(again.meta.content, '#F6F2EB');
assert.equal(saved.has(key), false);
const blocked = load({systemDark: true, blocked: true});
assert.equal(blocked.meta.content, '#12181F');
blocked.setMode('light');
assert.equal(blocked.root.dataset.theme, 'light');
console.log('Theme defaults, OS changes, manual overrides, persistence, cross-tab updates, and blocked storage verified.');
