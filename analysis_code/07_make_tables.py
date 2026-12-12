"""Step 7. Turn results/*.json into the LaTeX tables used in the paper (written to ../arxiv/tables/)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'arxiv', 'tables'); os.makedirs(OUT, exist_ok=True)
L = lambda n: json.load(open(os.path.join(HERE, 'results', n)))
we, pc, pd, be, ps = L('within_engine.json')['engines'], L('pooling_curve.json'), L('pooling_difference.json'), L('between_engine.json'), L('p_sensitivity.json')
order = ['chatgpt', 'gemini', 'AI Mode', 'google overview', 'perplexity', 'claude']
def w(name, txt): open(os.path.join(OUT, name), 'w').write(txt)
ci = lambda v, d=1: '[%.*f, %.*f]' % (d, v[0], d, v[1])
# Table: pooling
ks = [1, 2, 3, 5, 7, 10]; row = lambda lab, arr: lab + ' & ' + ' & '.join('%.1f' % arr[k - 1] for k in ks) + ' \\\\\n'
t = '\\begin{table}[t]\n\\centering\n\\caption{Similarity (\\%) of pooled lists between engines by number of pooled runs per engine ($k$). Point estimates from random $k$-run draws; the last block gives the rise from $k=1$ to $k=10$ with a 95\\% bootstrap interval over runs.}\n\\label{tab:pool}\n\\small\n\\begin{tabular}{lcccccc}\n\\toprule\n & $k{=}1$ & $k{=}2$ & $k{=}3$ & $k{=}5$ & $k{=}7$ & $k{=}10$ \\\\\n\\midrule\n'
t += row('ChatGPT vs AI Mode, Jaccard', pc['ChatGPT vs AI Mode']['J']) + row('ChatGPT vs AI Mode, RBO', pc['ChatGPT vs AI Mode']['RBO'])
t += row('Mean of 15 engine pairs, Jaccard', pc['Mean of 15 pairs']['J']) + row('Mean of 15 engine pairs, RBO', pc['Mean of 15 pairs']['RBO'])
t += '\\midrule\n\\multicolumn{7}{l}{Rise from $k{=}1$ to $k{=}10$ (percentage points, 95\\% interval)}\\\\\n'
for nm in ('ChatGPT vs AI Mode', 'Mean of 15 pairs'):
    d = pd[nm]
    t += '\\multicolumn{7}{l}{\\quad %s: Jaccard $%+.1f$ %s; RBO $%+.1f$ %s}\\\\\n' % (nm.replace('Mean of 15 pairs', 'Mean of 15 engine pairs'), d['point_diff_J'], ci(d['J_ci']), d['point_diff_RBO'], ci(d['RBO_ci']))
t += '\\bottomrule\n\\end{tabular}\n\\end{table}\n'; w('tab_pool.tex', t)
# Table: within-engine
t = '\\begin{table}[t]\n\\centering\n\\caption{Within-engine similarity (\\%, mean over pairs of runs) with 95\\% bootstrap intervals over runs. ``J random\'\' is the simulated random-list baseline and ``J closed\'\' is Eq.~\\ref{eq:ej} with the engine\'s mean list length and pool size.}\n\\label{tab:self}\n\\footnotesize\n\\begin{tabular}{lrrcrrcr}\n\\toprule\nEngine & Names/run & Pool & J obs. [95\\% CI] & J random & J closed & RBO obs. [95\\% CI] & RBO random \\\\\n\\midrule\n'
for m in order:
    o = we[m]; t += '%s & %.1f & %d & %.1f %s & %.1f & %.1f & %.1f %s & %.1f \\\\\n' % (o['label'], o['names_per_run'], o['pool'], 100 * o['J_obs'], ci([100 * x for x in o['J_ci']]), 100 * o['J_rand'], 100 * o['J_closed'], 100 * o['RBO_obs'], ci([100 * x for x in o['RBO_ci']]), 100 * o['RBO_rand'])
t += '\\bottomrule\n\\end{tabular}\n\\end{table}\n'; w('tab_self.tex', t)
# Table: chance-corrected
t = '\\begin{table}[t]\n\\centering\n\\caption{Chance-corrected within-engine similarity, $\\kappa=(\\text{obs}-\\text{random})/(1-\\text{random})$ with the simulated random baselines of Table~\\ref{tab:self} held fixed (95\\% bootstrap intervals over runs), and the part of RBO$_{\\mathrm{EXT}}$ that comes from extrapolation: its share of the value (with interval) and the depth weight $p^{l}$ for $p=0.9$ and mean list length $l$.}\n\\label{tab:chance}\n\\footnotesize\n\\begin{tabular}{lccccc}\n\\toprule\nEngine & $\\kappa_J$ [95\\% CI] & $\\kappa_{\\mathrm{RBO}}$ [95\\% CI] & Extrapolated share of value [95\\% CI] & Weight $p^{l}$ \\\\\n\\midrule\n'
t = t.replace('lccccc', 'lcccc')
for m in order:
    o = we[m]; t += '%s & %.2f %s & %.2f %s & %.2f %s & %.2f \\\\\n' % (o['label'], o['kappa_J'], ci(o['kJ_ci'], 2), o['kappa_RBO'], ci(o['kR_ci'], 2), o['extrap_value_share'], ci(o['extrap_share_ci'], 2), o['extrap_weight_p_l'])
t += '\\bottomrule\n\\end{tabular}\n\\end{table}\n'; w('tab_chance.tex', t)
# Table: between engines
t = '\\begin{table}[t]\n\\centering\n\\caption{Between-engine similarity (\\%, run versus run) with 95\\% bootstrap intervals over runs, and the random-list baseline.}\n\\label{tab:cross}\n\\footnotesize\n\\begin{tabular}{lcrcr}\n\\toprule\nPair & J obs. [95\\% CI] & J random & RBO obs. [95\\% CI] & RBO random \\\\\n\\midrule\n'
for r in be: t += '%s & %.1f %s & %.1f & %.1f %s & %.1f \\\\\n' % (r['pair'], r['J'], ci(r['J_ci']), r['J_rand'], r['RBO'], ci(r['RBO_ci']), r['RBO_rand'])
t += '\\bottomrule\n\\end{tabular}\n\\end{table}\n'; w('tab_cross.tex', t)
# Table: sensitivity to p
cols = ['ChatGPT', 'Gemini', 'Google AI Mode', 'Google AI Overview', 'Perplexity', 'Claude', 'Between (mean)']
t = '\\begin{table}[t]\n\\centering\n\\caption{RBO (\\%) by persistence parameter $p$: within-engine, and mean between-engine.}\n\\label{tab:sens}\n\\small\n\\begin{tabular}{lrrrrrrr}\n\\toprule\n$p$ & ChatGPT & Gemini & AI Mode & AI Overview & Perplexity & Claude & Between (mean) \\\\\n\\midrule\n'
for p, r in ps.items(): t += '%s & ' % p + ' & '.join('%.1f' % r[c] for c in cols) + ' \\\\\n'
t += '\\bottomrule\n\\end{tabular}\n\\end{table}\n'; w('tab_sens.tex', t)
print('tables written to', os.path.abspath(OUT))
