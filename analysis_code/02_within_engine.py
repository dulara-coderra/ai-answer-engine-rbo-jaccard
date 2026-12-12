"""Step 2. Within-engine similarity between runs (Table 2), random-list baselines, closed-form
chance level, chance-corrected values, RBO observed/extrapolated split, and bootstrap CIs over runs.
Bootstrap: resample the 10 runs of an engine with replacement (B=2000); pairs formed from the same
original run are skipped. Random baselines are held at their full-sample values inside the bootstrap."""
import itertools, json, random
import numpy as np
from common import *
random.seed(1); np.random.seed(1)
runs = load_runs(); B = 2000; DRAWS = 600
out = {}
for m in M:
    R = runs[m]; n = len(R)
    Jm = np.zeros((n, n)); Rm = np.zeros((n, n)); Mn = np.zeros((n, n))
    for i, j in itertools.combinations(range(n), 2):
        Jm[i, j] = Jm[j, i] = jaccard(R[i], R[j])
        e, mn = rbo_parts(R[i], R[j]); Rm[i, j] = Rm[j, i] = e; Mn[i, j] = Mn[j, i] = mn
    iu = np.triu_indices(n, 1)
    J_obs, R_obs, Min_obs = Jm[iu].mean(), Rm[iu].mean(), Mn[iu].mean()
    pool = sorted({k for r in R for k in r}); N = len(pool); lens = [len(r) for r in R]
    # uniform random-list baseline: random ordered lists of the real run lengths from the engine's pool
    jr, rr = [], []
    for _ in range(DRAWS):
        a, b = random.sample(range(n), 2)
        x = random.sample(pool, lens[a]); y = random.sample(pool, lens[b])
        jr.append(jaccard(x, y)); rr.append(rbo_ext(x, y))
    J_rand, R_rand = np.mean(jr), np.mean(rr)
    lbar = np.mean(lens); ej = (lbar ** 2 / N) / (2 * lbar - lbar ** 2 / N)
    # bootstrap over runs
    bj, br, bkj, bkr, bsh = [], [], [], [], []
    for _ in range(B):
        idx = np.random.randint(0, n, n)
        mask = idx[:, None] != idx[None, :]
        np.fill_diagonal(mask, False)
        jj = Jm[np.ix_(idx, idx)][mask].mean(); rr_ = Rm[np.ix_(idx, idx)][mask].mean()
        mm = Mn[np.ix_(idx, idx)][mask].mean()
        bj.append(jj); br.append(rr_); bkj.append((jj - J_rand) / (1 - J_rand)); bkr.append((rr_ - R_rand) / (1 - R_rand))
        bsh.append(1 - mm / rr_)
    ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    out[m] = dict(label=LABEL[m], names_per_run=lbar, pool=N, J_obs=J_obs, J_rand=J_rand, J_closed=ej,
                  RBO_obs=R_obs, RBO_rand=R_rand, kappa_J=(J_obs - J_rand) / (1 - J_rand),
                  kappa_RBO=(R_obs - R_rand) / (1 - R_rand), rbo_min=Min_obs,
                  extrap_value_share=1 - Min_obs / R_obs, extrap_weight_p_l=P ** lbar,
                  J_ci=ci(bj), RBO_ci=ci(br), kJ_ci=ci(bkj), kR_ci=ci(bkr), extrap_share_ci=ci(bsh),
                  _boot=dict(J=bj, R=br, kJ=bkj, kR=bkr))
# ranking stability over bootstrap resamples
def top_freq(key):
    arr = np.array([out[m]['_boot'][key] for m in M]); best = arr.argmax(0)
    return {LABEL[m]: float((best == i).mean()) for i, m in enumerate(M)}
stab = dict(top_by_J=top_freq('J'), top_by_RBO=top_freq('R'), top_by_kappaJ=top_freq('kJ'), top_by_kappaRBO=top_freq('kR'))
pj = np.array(out['perplexity']['_boot']['J']); po = np.array(out['google overview']['_boot']['J'])
rj = np.array(out['perplexity']['_boot']['R']); ro = np.array(out['google overview']['_boot']['R'])
stab['P(Perplexity J > AI Overview J)'] = float((pj > po).mean())
stab['P(Perplexity RBO > AI Overview RBO)'] = float((rj > ro).mean())
for m in M: out[m].pop('_boot')
json.dump(dict(engines=out, stability=stab), open('results/within_engine.json', 'w'), indent=1)
print('%-20s %5s %4s | %-18s %-18s | J_rand J_cl | %-18s RBOrand | kJ  kR  extrap_val extrap_w' % ('engine','n/run','pool','J obs [CI]','RBO obs [CI]','kappa_J [CI]'))
for m in M:
    o = out[m]
    print('%-20s %5.1f %4d | %.3f [%.3f,%.3f] %.3f [%.3f,%.3f] | %.3f %.3f | %.2f [%.2f,%.2f] %.3f | %.2f %.2f  %.2f [%.2f,%.2f] %.2f' % (
        o['label'], o['names_per_run'], o['pool'], o['J_obs'], *o['J_ci'], o['RBO_obs'], *o['RBO_ci'], o['J_rand'], o['J_closed'],
        o['kappa_J'], *o['kJ_ci'], o['RBO_rand'], o['kappa_RBO'], o['kappa_RBO'], o['extrap_value_share'], *o['extrap_share_ci'], o['extrap_weight_p_l']))
print(json.dumps(stab, indent=1))
