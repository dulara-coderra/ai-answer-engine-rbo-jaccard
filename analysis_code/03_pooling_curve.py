"""Step 3. Pooled similarity between two engines as the number of pooled runs k grows (Table 1 / Fig 1).
Point estimate: for each k, draw random k-run subsets of each engine (200 draws for ChatGPT vs AI Mode, 60 for
other pairs), build the consensus list of each, and average Jaccard and RBO.
Bootstrap (over runs): resample each engine's 10 runs with replacement, repeat the k-subset draws on the
resampled runs. Intervals are 2.5/97.5 percentiles. Sizes are reduced for speed; see ARGS."""
import itertools, json, random, sys
import numpy as np
from common import *
random.seed(3); np.random.seed(3)
runs = load_runs()
def curve(Ra, Rb, draws):
    n_a, n_b = len(Ra), len(Rb); J, R = [], []
    for k in range(1, 11):
        jj, rr = [], []
        for _ in range(draws):
            A = random.sample(range(n_a), k); Bs = random.sample(range(n_b), k)
            ca = consensus([Ra[i] for i in A]); cb = consensus([Rb[i] for i in Bs])
            jj.append(jaccard(ca, cb)); rr.append(rbo_ext(ca, cb))
        J.append(np.mean(jj)); R.append(np.mean(rr))
    return np.array(J), np.array(R)
out = {}
# (a) ChatGPT vs AI Mode
B1, D1 = (int(sys.argv[1]) if len(sys.argv) > 1 else 300), 40
Ja, Ra_ = curve(runs['chatgpt'], runs['AI Mode'], 200)
bj, br = [], []
for _ in range(B1):
    a = [runs['chatgpt'][i] for i in np.random.randint(0, 10, 10)]; b = [runs['AI Mode'][i] for i in np.random.randint(0, 10, 10)]
    j, r = curve(a, b, D1); bj.append(j); br.append(r)
pc = lambda v: np.percentile(np.array(v), [2.5, 97.5], axis=0)
out['ChatGPT vs AI Mode'] = dict(J=(100 * Ja).tolist(), RBO=(100 * Ra_).tolist(), J_ci=(100 * pc(bj)).tolist(), RBO_ci=(100 * pc(br)).tolist())
# (b) mean over all 15 engine pairs
B2, D2 = (int(sys.argv[2]) if len(sys.argv) > 2 else 100), 8
pairs = list(itertools.combinations(M, 2))
PJ, PR = [], []
for a, b in pairs:
    j, r = curve(runs[a], runs[b], 60); PJ.append(j); PR.append(r)
Jm, Rm = np.mean(PJ, 0), np.mean(PR, 0)
bj, br = [], []
for _ in range(B2):
    boot = {m: [runs[m][i] for i in np.random.randint(0, 10, 10)] for m in M}
    js, rs = [], []
    for a, b in pairs:
        j, r = curve(boot[a], boot[b], D2); js.append(j); rs.append(r)
    bj.append(np.mean(js, 0)); br.append(np.mean(rs, 0))
out['Mean of 15 pairs'] = dict(J=(100 * Jm).tolist(), RBO=(100 * Rm).tolist(), J_ci=(100 * pc(bj)).tolist(), RBO_ci=(100 * pc(br)).tolist())
out['_settings'] = dict(B_chatgpt_aimode=B1, draws_boot_1=D1, B_all_pairs=B2, draws_boot_2=D2)
json.dump(out, open('results/pooling_curve.json', 'w'), indent=1)
for name, o in out.items():
    if name.startswith('_'): continue
    print(name)
    for k in (0, 1, 2, 4, 6, 9):
        print('  k=%2d  Jaccard %.1f [%.1f,%.1f]   RBO %.1f [%.1f,%.1f]' % (k + 1, o['J'][k], o['J_ci'][0][k], o['J_ci'][1][k], o['RBO'][k], o['RBO_ci'][0][k], o['RBO_ci'][1][k]))
