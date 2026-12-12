"""Step 5. Within-engine RBO (%) for p in {0.5,0.8,0.9,0.95,0.98}, and the mean between-engine RBO (Table 5)."""
import itertools, json
import numpy as np
from common import *
runs = load_runs(); out = {}
for p in (0.5, 0.8, 0.9, 0.95, 0.98):
    row = {}
    for m in M:
        R = runs[m]; row[LABEL[m]] = 100 * np.mean([rbo_ext(R[i], R[j], p) for i, j in itertools.combinations(range(10), 2)])
    row['Between (mean)'] = 100 * np.mean([rbo_ext(x, y, p) for a, b in itertools.combinations(M, 2) for x in runs[a] for y in runs[b]])
    out[p] = row
    print(p, {k: round(v, 1) for k, v in row.items()})
json.dump(out, open('results/p_sensitivity.json', 'w'), indent=1)
