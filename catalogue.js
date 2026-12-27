'use strict';
const catalogue = document.querySelector('#catalogue');
const tools = document.querySelector('#catalogue-controls');
const field = document.querySelector('#filter');
const order = document.querySelector('#catalogue-order');
const status = document.querySelector('#count');
const empty = document.querySelector('#no-notes');
const areaFilters = [...tools.querySelectorAll('[data-filter-area]')];
const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const rows = [...catalogue.querySelectorAll('[data-note]')].map((node, index) => {
  const numbers = (node.dataset.numbers || '').split(' ').filter(n => /^\d+$/.test(n));
  return {
    node, numbers, index: Number(node.dataset.sourceOrder ?? index), area: node.dataset.area,
    lastNumber: Math.max(0, ...numbers.map(Number).filter(Number.isSafeInteger)),
    time: Number(node.dataset.posted), stars: Number(node.dataset.significance), priority: Number(node.dataset.priority || 0),
    search: normalize(node.textContent + ' ' + node.dataset.search)
  };
});
const totalNotes = rows.reduce((sum, r) => sum + r.numbers.length, 0);
const params = new URL(location.href).searchParams;
let area = areaFilters.some(b => b.dataset.filterArea === params.get('area'))
  ? params.get('area') : '';
field.value = params.get('q') || '';
order.value = params.get('sort') === 'significance' ? 'significance' : 'newest';
tools.hidden = false;

function update(reorder = false) {
  if (reorder) {
    const compare = order.value === 'significance'
      ? (a, b) => b.stars - a.stars || b.priority - a.priority || b.time - a.time || a.index - b.index
      : (a, b) => b.time - a.time || b.lastNumber - a.lastNumber || a.index - b.index;
    for (const r of [...rows].sort(compare)) {
      catalogue.append(r.node);
    }
  }
  const text = normalize(field.value).trim();
  const locator = text.match(/^(?:(?:slop[ -]*)?|[№#]\s*)0*(\d+)$/)
    || text.match(/(?:^|[\s\[(,])(?:slop[ -]*)?note[ ~:#№-]*(\d+)\b/);
  const number = locator && String(Number(locator[1]));
  const query = text.split(/\s+/).filter(Boolean);
  let visible = 0;
  let visibleNotes = 0;
  for (const r of rows) {
    const match = (!area || area === r.area) &&
      (number ? r.numbers.includes(number) : query.every(t => r.search.includes(t)));
    if (match && number && r.numbers.indexOf(number) > 0) {
      const child = r.node.querySelector('[data-child-number="' + number + '"]');
      child.closest('details').open = true;
    }
    r.node.hidden = !match;
    if (match) {
      visible++;
      visibleNotes += number ? 1 : r.numbers.length;
    }
  }
  for (const btn of areaFilters) btn.setAttribute('aria-pressed', String(btn.dataset.filterArea === area));
  status.textContent = visibleNotes + ' of ' + totalNotes + ' notes';
  empty.hidden = visible > 0;
  const url = new URL(location.href);
  const prefs = {sort: order.value === 'significance' ? 'significance' : '', area, q: field.value.trim()};
  for (const [key, value] of Object.entries(prefs)) {
    if (value) url.searchParams.set(key,value); else url.searchParams.delete(key);
  }
  if (url.href !== location.href) history.replaceState(history.state, '', url);
}

tools.addEventListener('click', e => {
  const btn = e.target.closest('[data-filter-area]');
  if (btn && tools.contains(btn)) { area = btn.dataset.filterArea; update(); }
});
catalogue.addEventListener('click', e => {
  const btn = e.target.closest('[data-card-area]');
  if (!btn || !catalogue.contains(btn)) return;
  area = btn.dataset.cardArea;
  update();
  areaFilters.find(x => x.dataset.filterArea === area)?.focus();
});
order.addEventListener('change', () => update(true));
field.addEventListener('input', () => update());
update(true);
