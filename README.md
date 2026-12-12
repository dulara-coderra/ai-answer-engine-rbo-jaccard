# ai-answer-engine-rbo-jaccard

Code behind "Run Pooling and List Length Distort Jaccard in AI Answer-Engine Audits: Chance Baselines and Rank-Biased Overlap" (Coderra Pty Ltd).

AI answer engines return short ranked lists of businesses that change from run to run. This repository compares the Jaccard index with rank-biased overlap (RBO) on repeated runs of six engines (ChatGPT, Gemini, Google AI Mode, Google AI Overview, Perplexity, Claude): how pooling runs and list length move each measure, random-list chance baselines, and bootstrap intervals over runs.

**Data:** one prompt ("Which dental clinics in Brisbane, Australia offer dental fillings?"), ten runs per engine, collected by hand through free consumer interfaces. This is a pilot; all results are for one prompt.

## Layout
- `analysis_code/` the analysis scripts, extracted run lists (`data6.json`) and result files. Start with `analysis_code/README.md`.
- `figures_src/fig_arxiv.py` draws Figures 1 and 2 from the result files.

## Run
Needs Python 3 and `numpy` (and `matplotlib` for the figures).
```
cd analysis_code
python3 02_within_engine.py     # within-engine similarity, chance baselines, bootstrap
python3 04_between_engine.py
python3 05_p_sensitivity.py
python3 06_weighted_null.py
```
The pooling scripts (`03_*.py`) take a few minutes. `./run_all.sh path/to/minimumruns.xlsx` re-runs everything from the raw workbook.

## Status
Preprint in preparation. No licence has been chosen yet.
