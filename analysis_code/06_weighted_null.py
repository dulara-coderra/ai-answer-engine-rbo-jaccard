"""Step 6. Alternative within-engine chance baseline: random lists of the real run lengths drawn from the
engine's pool WITH probability proportional to each name's inclusion frequency (without replacement),
instead of uniformly. Because the frequencies come from the same runs, this null partly reproduces the
observed structure, so it is expected to be higher than the uniform one."""
import json, random
import numpy as np
from common import *
rng = np.random.default_rng(7); random.seed(7); runs = load_runs(); out = {}
print('%-20s %9s %9s | %9s %9s' % ('engine', 'J unif', 'J freq', 'RBO unif', 'RBO freq'))
for m in M:
    R = runs[m]; pool = sorted({k for r in R for k in r}); fr = np.array([sum(k in r for r in R) for k in pool], float); w = fr / fr.sum()
    lens = [len(r) for r in R]; ju, jf, ru, rf = [], [], [], []
    for _ in range(1200):
        a, b = random.sample(range(10), 2)
        x = random.sample(pool, lens[a]); y = random.sample(pool, lens[b])
        ju.append(jaccard(x, y)); ru.append(rbo_ext(x, y))
        x = list(rng.choice(pool, lens[a], replace=False, p=w)); y = list(rng.choice(pool, lens[b], replace=False, p=w))
        jf.append(jaccard(x, y)); rf.append(rbo_ext(x, y))
    out[LABEL[m]] = dict(J_uniform=100 * np.mean(ju), J_freq=100 * np.mean(jf), RBO_uniform=100 * np.mean(ru), RBO_freq=100 * np.mean(rf))
    o = out[LABEL[m]]; print('%-20s %9.1f %9.1f | %9.1f %9.1f' % (LABEL[m], o['J_uniform'], o['J_freq'], o['RBO_uniform'], o['RBO_freq']))
json.dump(out, open('results/weighted_null.json', 'w'), indent=1)
