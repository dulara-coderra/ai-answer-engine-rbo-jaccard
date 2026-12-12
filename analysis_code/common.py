"""Shared helpers: data loading, Jaccard, RBO (extrapolated, Webber et al. 2010 Eq. 32), consensus ranking."""
import json, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
M = ['chatgpt', 'gemini', 'AI Mode', 'google overview', 'perplexity', 'claude']
LABEL = {'chatgpt': 'ChatGPT', 'gemini': 'Gemini', 'AI Mode': 'Google AI Mode',
         'google overview': 'Google AI Overview', 'perplexity': 'Perplexity', 'claude': 'Claude'}
ALIAS = {'edward street': 'edward st'}   # two spellings of one business
P = 0.9

def load_runs():
    """engine -> list of runs; each run is an ordered list of distinct business keys."""
    data = json.load(open(os.path.join(HERE, 'data6.json')))['data']
    runs = {}
    for m in M:
        runs[m] = []
        for r in data[m]:
            seen, out = set(), []
            for k in r:
                k = ALIAS.get(k, k)
                if k not in seen:
                    seen.add(k); out.append(k)
            runs[m].append(out)
    return runs

def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b)

def _overlaps(S, T):
    s, l = len(S), len(T)
    X, ss, tt = [], set(), set()
    for d in range(1, l + 1):
        if d <= s: ss.add(S[d - 1])
        tt.add(T[d - 1]); X.append(len(ss & tt))
    return X

def rbo_parts(S, T, p=P):
    """Return (rbo_ext, rbo_min). rbo_min = observed part: (1-p)/p * sum_{d<=l} X_d/d * p^d.
    rbo_ext adds the extrapolation terms (Webber et al. 2010, Eq. 32)."""
    if len(S) > len(T): S, T = T, S
    s, l = len(S), len(T)
    if s == 0: return 0.0, 0.0
    X = _overlaps(S, T)
    Xs, Xl = X[s - 1], X[l - 1]
    a = sum(X[d - 1] / d * p ** d for d in range(1, l + 1))
    b = sum(Xs * (d - s) / (s * d) * p ** d for d in range(s + 1, l + 1))
    ext = (1 - p) / p * (a + b) + ((Xl - Xs) / l + Xs / s) * p ** l
    return ext, (1 - p) / p * a

def rbo_ext(S, T, p=P):
    return rbo_parts(S, T, p)[0]

def consensus(lists):
    """Names sorted by number of runs listing them (desc), ties by mean rank, then name."""
    cnt = collections.Counter(); pos = collections.defaultdict(list)
    for r in lists:
        for i, k in enumerate(r): cnt[k] += 1; pos[k].append(i)
    return sorted(cnt, key=lambda k: (-cnt[k], np.mean(pos[k]), k))

# sanity checks
assert abs(rbo_ext(list('abc'), list('abc')) - 1) < 1e-12
assert abs(rbo_ext(list('abc'), list('abcdef')) - 1) < 1e-12
assert rbo_ext(list('abc'), list('xyz')) == 0
