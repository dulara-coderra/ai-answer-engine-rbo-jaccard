"""Step 1. Read the raw answers and extract the ordered business list of every run.
Input : minimumruns.xlsx (one sheet per engine, column D = pasted answer, one row per run)
Output: data6.json  {data: {engine: [ordered list of name keys per run]}, disp: {key: display name}}
Uses load.py (xlsx reader) and parse.py (name extraction and normalisation)."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from load import load
from parse import parse
SRC = sys.argv[1] if len(sys.argv) > 1 else 'minimumruns.xlsx'
d = load(SRC)
SH = ['chatgpt', 'gemini', 'AI Mode', 'google overview', 'perplexity', 'claude']
data = {}; disp = {}
for sh in SH:
    s = d[sh]; runs = []
    for r in sorted(x for x in s if x >= 2):
        t = s[r].get(3)
        if not t: runs.append(None); continue
        p = parse(t)
        for k, v in p: disp.setdefault(k, v)
        runs.append([k for k, _ in p])
    data[sh] = runs
    print(sh, len(runs), [None if a is None else len(a) for a in runs])
json.dump(dict(data=data, disp=disp), open(os.path.join(HERE, 'data6.json'), 'w'))
