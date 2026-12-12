from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent   # outputs and CSV paths work from any directory

# Set a professional, academic style
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "legend.fontsize": 10,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.dpi": 100,  # on-screen size; saved files use savefig.dpi
    "savefig.dpi": 300,
    "savefig.bbox": "tight"
})

# ==========================================
# PLOT 1: The Pooling Illusion (Line Chart)
# ==========================================
runs = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

# Values from analysis_code/results/pooling_curve.json
jaccard_chatgpt_aimode = np.array([20.4, 25.7, 30.4, 33.3, 36.9, 38.7, 40.8, 43.8, 45.2, 46.7])
rbo_chatgpt_aimode = np.array([36.2, 37.3, 38.1, 38.9, 40.8, 40.7, 41.1, 41.9, 42.6, 41.7])
jaccard_avg = np.array([15.8, 17.4, 18.9, 19.6, 20.3, 20.8, 21.4, 21.5, 21.8, 22.0])
rbo_avg = np.array([35.2, 36.7, 35.8, 36.4, 36.2, 36.1, 36.0, 36.5, 36.3, 35.4])

fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.plot(runs, jaccard_chatgpt_aimode, 'o--', color='black', lw=1.8, label='ChatGPT vs AI Mode (Jaccard)')
ax1.plot(runs, rbo_chatgpt_aimode, 'o-', color='black', label='ChatGPT vs AI Mode (RBO)')
ax1.plot(runs, jaccard_avg, 's--', color='0.45', lw=1.8, label='Mean of 15 pairs (Jaccard)')
ax1.plot(runs, rbo_avg, 's-', color='0.45', lw=1.8, label='Mean of 15 pairs (RBO)')

ax1.set_xlabel("Number of Runs Pooled (k)")
ax1.set_ylabel("Similarity (%)")
ax1.set_xticks(runs)
ax1.set_ylim(10, 50)
ax1.legend(loc='lower right')
ax1.grid(True, linestyle=':', alpha=0.7)
fig1.savefig(HERE / "fig1_pooling_illusion.pdf") # Save as PDF for LaTeX
fig1.savefig(HERE / "fig1_pooling_illusion.png") # Save as PNG for preview

# ==========================================
# PLOT 2: The Length Bias (Bar Chart)
# ==========================================
engines = ['ChatGPT', 'Gemini', 'AI Mode', 'AI Overview', 'Perplexity', 'Claude']
x = np.arange(len(engines))
width = 0.2

# Values from analysis_code/results/within_engine.json
jaccard_obs = [36.1, 64.2, 53.3, 61.4, 73.5, 52.0]
jaccard_rand = [24.8, 41.1, 32.1, 33.9, 50.1, 29.7]
rbo_obs = [47.3, 76.0, 71.6, 82.9, 75.6, 64.0]
rbo_rand = [26.9, 46.7, 32.4, 37.7, 36.9, 28.2]

fig2, ax2 = plt.subplots(figsize=(10, 5))
# Observed vs random baseline, for both metrics (offsets -1.5, -0.5, +0.5, +1.5 widths)
ax2.bar(x - 1.5*width, jaccard_obs, width, label='Jaccard (Observed)', color='tab:gray', edgecolor='black')
ax2.bar(x - 0.5*width, jaccard_rand, width, label='Jaccard (Random Baseline)', color='tab:gray', alpha=0.4, hatch='//', edgecolor='black')
ax2.bar(x + 0.5*width, rbo_obs, width, label='RBO (Observed)', color='0.15', edgecolor='black')
ax2.bar(x + 1.5*width, rbo_rand, width, label='RBO (Random Baseline)', color='0.15', alpha=0.4, hatch='\\\\', edgecolor='black')

ax2.set_ylabel("Similarity Score (%)")
ax2.set_xticks(x)
ax2.set_xticklabels(engines)
ax2.legend(loc='upper left', ncol=2)
ax2.set_ylim(0, 100)
fig2.savefig(HERE / "fig2_length_bias.pdf")
fig2.savefig(HERE / "fig2_length_bias.png")

print("Figures 1 and 2 generated.")