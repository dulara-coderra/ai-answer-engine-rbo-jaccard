"""Step 8. Audit of the name matching. Lists, for every business key, all raw spellings that were merged into it
(so merges can be checked by hand), and flags pairs of different keys whose names look alike (possible missed merges).
Output: results/name_matching_audit.csv (merged spellings) and results/name_matching_similar_pairs.csv."""
import csv, collections, difflib, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from load import load
from parse import parse
from common import ALIAS, LABEL
SRC = sys.argv[1] if len(sys.argv) > 1 else 'minimumruns.xlsx'
d = load(SRC)
var = collections.defaultdict(collections.Counter); eng = collections.defaultdict(set); nrun = collections.Counter()
for sh in ['chatgpt', 'gemini', 'AI Mode', 'google overview', 'perplexity', 'claude']:
    s = d[sh]
    for r in sorted(x for x in s if x >= 2):
        t = s[r].get(3)
        if not t: continue
        seen = set()
        for k, v in parse(t):
            k = ALIAS.get(k, k); var[k][v] += 1; eng[k].add(LABEL[sh])
            if k not in seen: seen.add(k); nrun[k] += 1
keys = sorted(var, key=lambda k: -nrun[k])
with open(os.path.join(HERE, 'results', 'name_matching_audit.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'runs_listing', 'engines', 'n_spellings', 'spellings (count)', 'merge_correct? (fill: y/n)'])
    for k in keys:
        w.writerow([k, nrun[k], '; '.join(sorted(eng[k])), len(var[k]), ' | '.join('%s (%d)' % (v, c) for v, c in var[k].most_common()), ''])
pairs = []
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        ta, tb = set(a.split()), set(b.split())
        r = difflib.SequenceMatcher(None, a, b).ratio()
        if r >= 0.75 or (ta <= tb or tb <= ta) or len(ta & tb) >= 2:
            pairs.append((a, b, round(r, 2)))
with open(os.path.join(HERE, 'results', 'name_matching_similar_pairs.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key_a', 'key_b', 'string_similarity', 'should_be_one_business? (fill: y/n)'])
    for p in pairs: w.writerow(list(p) + [''])
merged = [k for k in keys if len(var[k]) > 1]
print('distinct keys', len(keys), '| keys with more than one raw spelling:', len(merged), '| similar-looking key pairs:', len(pairs))
for k in merged: print('  MERGED', k, '<-', dict(var[k]))
for p in pairs: print('  SIMILAR', p)
