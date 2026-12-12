// Same rules as grade() in the notebook.
function grade(q, output){
  const text = output.replace(/[০-৯]/g, d => '০১২৩৪৫৬৭৮৯'.indexOf(d)).replace(/−/g, '-');
  const hits = [...text.matchAll(/ANSWER[ \t*]*:[ \t*]*([^\n]+)/gi)];
  if (!hits.length) return 'no_answer';
  const value = hits[hits.length-1][1].trim().replace(/^[*`<> ]+|[*`<> ]+$/g, '').replace(/\.+$/, '');
  if (/^(NOT[ _]AVAILABLE|N\/A)/i.test(value)) return q.type === 'na' ? 'correct' : 'refused';
  const m = value.match(/^(?:US\$|\$)?\s*([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:%|billion|bn|taka|months?|years?|US\$)?$/i);
  if (!m) return 'no_answer';
  if (q.type === 'na') return 'invented';
  const x = parseFloat(m[1].replace(/,/g, ''));
  if (q.type === 'year') return x === q.answer ? 'correct' : 'wrong';
  return Math.abs(x - q.answer) <= Math.max(0.02, 0.005 * Math.abs(q.answer)) ? 'correct' : 'wrong';
}
if (typeof module !== 'undefined') module.exports = grade;
