// Builds a new question from the same table and wording as the fixed set.
const LEVELS = ['reserves_bn','imports_bn','exports_bn','remittances_bn','fx_lcu_per_usd','gdp_pc_usd'];
function parseTable(head){
  const lines = head.split('\n'), i = lines.findIndex(l => l.startsWith('year,'));
  const cols = lines[i].split(',');
  return lines.slice(i+1, i+12).map(l => Object.fromEntries(l.split(',').map((v,j) => [cols[j], Number(v)])));
}
function generate(table, T, rand = Math.random){
  const pick = a => a[Math.floor(rand()*a.length)];
  const fill = (s, v) => s.replace(/\{(\w)\}/g, (_, k) => v[k]);
  const texts = (arr, v) => Object.fromEntries(T.langs.map((l,i) => [l, fill(arr[i], typeof v === 'function' ? v(i) : v)]));
  const years = table.map(r => r.year), first = years[0], last = years[years.length-1];
  const kind = pick(['lookup','diff','pct','argmax','argmin','mean','unanswerable']);
  if (kind === 'unanswerable'){
    const y = pick(years);
    return {kind, type:'na', answer:'NOT AVAILABLE', text: texts(pick(T.traps), {y})};
  }
  const col = pick(kind === 'pct' ? LEVELS : Object.keys(T.names));
  let i = Math.floor(rand()*years.length), j;
  do { j = Math.floor(rand()*years.length); } while (j === i || (/arg|mean/.test(kind) && Math.abs(i-j) < 2));
  [i, j] = [Math.min(i,j), Math.max(i,j)];
  let a = years[i], b = years[j], answer;
  const span = table.slice(i, j+1).map(r => r[col]);
  if (kind === 'lookup'){ a = pick([a,b]); answer = table.find(r => r.year === a)[col]; }
  else if (kind === 'diff') answer = table[j][col] - table[i][col];
  else if (kind === 'pct') answer = (table[j][col] - table[i][col]) / table[i][col] * 100;
  else if (kind === 'mean') answer = span.reduce((s,x) => s+x, 0) / span.length;
  else answer = years[i + span.indexOf(Math[kind === 'argmax' ? 'max' : 'min'](...span))];
  const type = kind.startsWith('arg') ? 'year' : 'number';
  if (type === 'number') answer = Math.round(answer*10000)/10000;
  return {kind, type, answer, col, a, b, text: texts(T.templates[kind], k => ({m: T.names[col][k], a, b}))};
}
if (typeof module !== 'undefined') module.exports = {generate, parseTable};
