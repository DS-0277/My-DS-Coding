// Lightweight calculator checks. Run with: node qa-check.js
// These check the page's calculation logic, not its visual layout in a browser.
const fs = require('node:fs');
const vm = require('node:vm');

const html = fs.readFileSync(new URL('./index.html', `file://${__filename}`), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
if (!script) throw new Error('Could not find the calculator script in index.html');

class Element {
  constructor(value = '') {
    this.value = value;
    this.checked = false;
    this.textContent = '';
    this.innerHTML = '';
    this.style = {};
    this.listeners = {};
  }
  addEventListener(type, callback) {
    (this.listeners[type] ||= []).push(callback);
  }
  fire(type) {
    for (const callback of this.listeners[type] || []) callback();
  }
}

const elements = {};
for (const [id, value] of Object.entries({ computeSize: '0.167', requestsInput: '15000000' })) {
  elements[id] = new Element(value);
}
for (const id of [
  'commitToggle', 'cdnToggle', 'endpointToggle', 'cacheToggle', 'resetButton', 'costRows',
  'baselineMetric', 'optimizedMetric', 'savingsMetric', 'savingsNote', 'unitMetric',
  'baselineTotal', 'baselineBarValue', 'optimizedBarValue', 'baselineBar', 'optimizedBar',
]) elements[id] ||= new Element();

vm.runInNewContext(script, {
  document: { getElementById: id => elements[id] },
  Intl,
  Number,
  Math,
});

const amount = element => Number(element.textContent.replace(/[$,]/g, ''));
const baseline = elements.baselineMetric.textContent;
if (baseline !== '$1,319.67' || elements.optimizedMetric.textContent !== baseline) {
  throw new Error(`Baseline and untouched scenario should match; got ${baseline} / ${elements.optimizedMetric.textContent}`);
}

elements.commitToggle.checked = true;
elements.commitToggle.fire('change');
if (!(amount(elements.optimizedMetric) < 1319.67)) throw new Error('Compute commitment did not lower scenario cost');

elements.cdnToggle.checked = true;
elements.cdnToggle.fire('change');
elements.endpointToggle.checked = true;
elements.endpointToggle.fire('change');
if (!(amount(elements.optimizedMetric) < 1319.67)) throw new Error('CDN and endpoint did not lower scenario cost');

elements.requestsInput.value = '0';
elements.requestsInput.fire('input');
if (elements.unitMetric.textContent !== '—') throw new Error('Zero requests should show a dash');

elements.requestsInput.value = '-10';
elements.requestsInput.fire('input');
if (elements.requestsInput.value !== '0') throw new Error('Negative requests should be clamped to zero');

elements.requestsInput.value = '1000000000';
elements.requestsInput.fire('input');
if (elements.requestsInput.value !== '100000000' || /NaN|Infinity/.test(elements.unitMetric.textContent)) {
  throw new Error('Very large requests should be capped without invalid math');
}

elements.resetButton.fire('click');
if (elements.optimizedMetric.textContent !== baseline || elements.requestsInput.value !== '15000000' ||
    elements.commitToggle.checked || elements.cdnToggle.checked || elements.endpointToggle.checked) {
  throw new Error('Reset did not restore the starting values');
}
if (Math.abs(amount(elements.optimizedMetric) + amount(elements.savingsMetric) - 1319.67) > 0.01) {
  throw new Error('Scenario cost plus savings should equal baseline cost');
}

console.log('PASS baseline and untouched scenario match at $1,319.67');
console.log('PASS commitment, CDN, and endpoint controls recalculate costs');
console.log('PASS zero, negative, and over-limit request inputs');
console.log('PASS reset returns to baseline');
console.log('PASS scenario cost + savings = baseline cost');
