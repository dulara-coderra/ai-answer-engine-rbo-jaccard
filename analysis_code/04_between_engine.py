"""Step 4. Between-engine similarity, run versus run (Table 4): all 15 engine pairs, observed J and RBO with
bootstrap CIs over runs (B=2000, both engines resampled), uniform random-list baseline from all 58 names
(300 draws per pair), and whether the observed value exceeds the baseline."""
import itertools, json, random
import numpy as np
from common import *
random.seed(5); np.random.seed(5)
runs = load_runs(); allnames = sorted({k for m in M for r in runs[m] for k in r}); B = 2000
rows = []
for a, b in itertools.combinations(M, 2):
    Ra, Rb = runs[a], runs[b]
    Jm = np.array([[jaccard(x, y) for y in Rb] for x in Ra]); Rm = np.array([[rbo_ext(x, y) for y in Rb] for x in Ra])
    jr, rr = [], []
    for _ in range(300):
        x = random.sample(allnames, len(random.choice(Ra))); y = random.sample(allnames, len(random.choice(Rb)))
        jr.append(jaccard(x, y)); rr.append(rbo_ext(x, y))
    bj, br = [], []
    for _ in range(B):
        i = np.random.randint(0, 10, 10); j = np.random.randint(0, 10, 10)
        bj.append(Jm[np.ix_(i, j)].mean()); br.append(Rm[np.ix_(i, j)].mean())
    ci = lambda v: [100 * float(np.percentile(v, 2.5)), 100 * float(np.percentile(v, 97.5))]
    rows.append(dict(pair=LABEL[a] + ' -- ' + LABEL[b], J=100 * Jm.mean(), J_ci=ci(bj), J_rand=100 * np.mean(jr),
                     RBO=100 * Rm.mean(), RBO_ci=ci(br), RBO_rand=100 * np.mean(rr),
                     J_above_chance=bool(ci(bj)[0] > 100 * np.mean(jr)), RBO_above_chance=bool(ci(br)[0] > 100 * np.mean(rr))))
rows.sort(key=lambda r: -r['RBO'])
json.dump(rows, open('results/between_engine.json', 'w'), indent=1)
for r in rows:
    print('%-32s J %.1f [%.1f,%.1f] rand %.1f %s | RBO %.1f [%.1f,%.1f] rand %.1f %s' % (r['pair'], r['J'], *r['J_ci'], r['J_rand'], 'above' if r['J_above_chance'] else 'NOT ABOVE', r['RBO'], *r['RBO_ci'], r['RBO_rand'], 'above' if r['RBO_above_chance'] else 'NOT ABOVE'))
print('pairs with Jaccard CI not above chance:', sum(not r['J_above_chance'] for r in rows), ' RBO:', sum(not r['RBO_above_chance'] for r in rows))
