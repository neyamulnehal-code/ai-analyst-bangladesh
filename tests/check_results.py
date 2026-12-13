"""Re-grades every published reply and compares the totals with the published tables.
Run from the repository root: python tests/check_results.py  (standard library only)"""
import collections, csv, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import grade

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'
questions = {q['id']: q for q in json.loads((DOCS / 'questions.json').read_text(encoding='utf-8'))['questions']}


def check(replies, totals, key):
    rows = list(csv.DictReader((DOCS / replies).open(encoding='utf-8-sig')))
    counts = collections.Counter()
    for r in rows:
        verdict = grade(questions[r['id']], r['output'])
        assert verdict == r['verdict'], (replies, r['id'], r['language'], verdict, r['verdict'])
        counts[r[key], r['language'], verdict] += 1
    for t in json.loads((DOCS / totals).read_text()):
        for v in ['correct', 'wrong', 'invented', 'refused', 'no_answer']:
            assert counts[t[key], t['language'], v] == t[v], (totals, t[key], t['language'], v)
    print(f'{replies}: {len(rows)} replies match {totals}')


check('graded_answers.csv', 'results.json', 'model')
check('finetune_answers.csv', 'finetune_results.json', 'variant')
