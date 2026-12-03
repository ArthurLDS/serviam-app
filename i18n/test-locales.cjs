const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const script = fs.readFileSync(__dirname + '/locale.js', 'utf8');
function select(languages, { language, href = 'https://arthurlds.github.io/serviam-app/' } = {}) {
  let redirect;
  vm.runInNewContext(script, { URL, navigator: {languages, language},
    location: {href, replace(url) { assert.equal(redirect, undefined); redirect = new URL(url); }} });
  return redirect ? redirect.pathname + redirect.search + redirect.hash : 'en';
}
const root = '/serviam-app/';
for (const [list, expected] of [
  [['pt-BR'],'pt-br/'], [['pt-PT'],'pt-pt/'], [['pt'],'pt-br/'], [['PT-pt'],'pt-pt/'],
  [['es-MX'],'es/'], [['it-CH'],'it/'], [['la-VA'],'la/'], [['sv-SE'],'sv/'], [['sv-FI'],'sv/'],
  [['de-DE','it-IT'],'it/'], [['en-GB','pt-BR'],'en'], [['fr-CA','de-DE'],'en'],
  [['fr'], 'en'], [[], 'en'], [[null, '', 'pt-AO'],'pt-br/'],
]) assert.equal(select(list), expected === 'en' ? expected : root + expected);
assert.equal(select([], {language:'es-ES'}), root+'es/');
assert.equal(select(['es'], {href:'https://arthurlds.github.io/serviam-app/index.html?promo=1#baixar'}), root+'es/?promo=1#baixar');
assert.equal(select(['pt-BR'], {href:'https://arthurlds.github.io/serviam-app/?lang=en#baixar'}), 'en');
console.log('18 locale routing cases passed.');
