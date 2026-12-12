"""Step 3b. Is the rise from k=1 to k=10 larger than run-to-run noise? Bootstrap over runs (B=2000) of the
difference  similarity(k=10) - similarity(k=1)  for Jaccard and RBO, ChatGPT vs AI Mode and mean of 15 pairs.
k=1 uses the mean over all single-run pairs (exact, no draws); k=10 uses the consensus of all resampled runs.
Caveat: resampling runs with replacement shrinks the set of names seen, which lowers the k=10 value, so this
difference is, if anything, conservative (understates the rise)."""
import itertools, json
import numpy as np
from common import *
np.random.seed(11); runs = load_runs(); B = 2000
def stat(a_runs, b_runs):
    k1j = np.mean([jaccard(x, y) for x in a_runs for y in b_runs]); k1r = np.mean([rbo_ext(x, y) for x in a_runs for y in b_runs])
    ca, cb = consensus(a_runs), consensus(b_runs)
    return k1j, k1r, jaccard(ca, cb), rbo_ext(ca, cb)
def run(pairs):
    pt = np.mean([stat(runs[a], runs[b]) for a, b in pairs], 0); d = []
    for _ in range(B):
        boot = {m: [runs[m][i] for i in np.random.randint(0, 10, 10)] for m in M}
        s = np.mean([stat(boot[a], boot[b]) for a, b in pairs], 0); d.append([s[2] - s[0], s[3] - s[1]])
    d = np.array(d) * 100
    return dict(point_diff_J=100 * (pt[2] - pt[0]), point_diff_RBO=100 * (pt[3] - pt[1]),
                J_ci=np.percentile(d[:, 0], [2.5, 97.5]).tolist(), RBO_ci=np.percentile(d[:, 1], [2.5, 97.5]).tolist(),
                P_J_rise_positive=float((d[:, 0] > 0).mean()), P_RBO_rise_positive=float((d[:, 1] > 0).mean()))
out = {'ChatGPT vs AI Mode': run([('chatgpt', 'AI Mode')]), 'Mean of 15 pairs': run(list(itertools.combinations(M, 2)))}
json.dump(out, open('results/pooling_difference.json', 'w'), indent=1); print(json.dumps(out, indent=1))
