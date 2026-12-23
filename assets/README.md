# Headline visuals

Embeddable images of the three results the root README leads with.
They are generated, not hand-edited: regenerate all three from the
repository root with

```sh
python3 assets/make_visuals.py
```

Dependencies: `numpy`, `pandas`, `matplotlib`. The script reads
`merged-df.csv` and `Question1.ipynb` from
`DATASCI-112 Final Project/DATASCI-112 Final Project/` and writes only
the PNGs below. It uses no randomness, so re-running it on unchanged
inputs reproduces the same images.

| File | Source | How it is made |
| --- | --- | --- |
| `death-ratios-vs-hdi.png` | Question 1, "Death Ratios vs HDI" 3×3 facet | Recomputed from `merged-df.csv` with the notebook's definition (each cause's share of deaths among the nine selected causes, rows with any missing indicator dropped, n = 4,905 country-years pooled 1990–2019). One deliberate fix: the linear trend lines are clipped at a death ratio of 0 instead of extrapolating to impossible negative shares, and y-axes start at 0. Y-axes keep free scales, as in the notebook. |
| `reference-ratio-distance-ranking.png` | Question 3 reference-ratio ranking (previously a table only) | New chart of the notebook's exact computation: 2019 only, reference ratio = mean 2019 death ratio of Japan, Switzerland, Singapore, South Korea and Italy (Monaco excluded), every other country/territory ranked by Euclidean distance to it (179 ranked; the chart shows the 10 closest and 10 farthest). Spearman correlations in the caption are recomputed on complete cases (n = 175) and match the notebook: ρ = −0.568 vs HDI, −0.648 vs life expectancy. |
| `mse-vs-num-features.png` | Question 1, "Best Model MSE vs. Number of Features" elbow | Exported from the figure saved in `Question1.ipynb`, with a caption band added stating that the MSE values are in-sample. The per-size MSE values are not saved as numbers in the repo and the subset search behind them took over thirty minutes on the author's desktop, so the export preserves the published curve exactly instead of risking different values from a re-run. `python3 assets/make_visuals.py --rerun-elbow` re-runs the original search (needs `scikit-learn`, slow) and redraws this image from scratch; only use it if you intend to supersede the saved values. |

Caveats that travel with these images (also printed on them): the
facet pools correlated country-years and its straight lines hide
nonlinearity; the death ratio is a share among nine selected causes,
not individual risk; the reference ratio is an empirical benchmark
chosen by life expectancy, so its life-expectancy correlation is
partly circular; the elbow's MSE depth is optimistic because models
are fit and evaluated on the same data after searching many subsets.
