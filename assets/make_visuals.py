#!/usr/bin/env python3
"""Regenerate the three headline visuals in this directory.

Run from the repository root:

    python3 assets/make_visuals.py

Inputs (read-only; nothing in the notebooks or data is changed):
  DATASCI-112 Final Project/DATASCI-112 Final Project/merged-df.csv
  DATASCI-112 Final Project/DATASCI-112 Final Project/Question1.ipynb

Outputs:
  assets/death-ratios-vs-hdi.png             (Question 1 facet, regenerated)
  assets/reference-ratio-distance-ranking.png (Question 3 ranking, new chart)
  assets/mse-vs-num-features.png              (Question 1 elbow, exported)

Fidelity notes
--------------
* Facet and ranking are recomputed from merged-df.csv with exactly the
  notebooks' definitions (see each function). The only deliberate change
  from the notebook facet is that the linear trend lines are clipped at
  a death ratio of 0 instead of extrapolating to impossible negative
  shares, and each panel's y-axis starts at 0.
* The elbow is exported from the figure saved in Question1.ipynb, with a
  caption band added. The underlying search (every subset of the nine
  causes, 5-fold grid-searched KNN per subset) took over thirty minutes
  on the author's desktop and its per-size MSE values are not saved as
  numbers anywhere in the repo, so re-running it here would risk
  publishing different values from the ones the README reports.
  `python3 assets/make_visuals.py --rerun-elbow` re-runs that original
  search (requires scikit-learn) and redraws the elbow from scratch;
  use it only if you intend to supersede the saved values.

Dependencies: numpy, pandas, matplotlib (scikit-learn only for
--rerun-elbow). No randomness is used; output is deterministic.
"""

import argparse
import base64
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA_DIR = ROOT / "DATASCI-112 Final Project" / "DATASCI-112 Final Project"
CSV_PATH = DATA_DIR / "merged-df.csv"
Q1_PATH = DATA_DIR / "Question1.ipynb"

# The nine selected causes, in the notebooks' order.
CAUSES = [
    "Alzheimer's Disease and Other Dementias",
    "Parkinson's Disease",
    "Cardiovascular Diseases",
    "Neoplasms",
    "Diabetes Mellitus",
    "Chronic Kidney Disease",
    "Chronic Respiratory Diseases",
    "Cirrhosis and Other Chronic Liver Diseases",
    "HIV/AIDS",
]

INK = "#1a1a1a"
POINT = "#3b6ea5"
TREND = "#c0392b"
CLOSE = "#1b7f6e"
FAR = "#b3541e"


def load() -> pd.DataFrame:
    return pd.read_csv(CSV_PATH)


def death_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """Each cause's share of deaths among the nine selected causes."""
    return df[CAUSES].div(df["Total Chronic Deaths"], axis=0)


# ---------------------------------------------------------------- facet
def make_facet(df: pd.DataFrame) -> Path:
    # Question1.ipynb: ratios plus the three metrics, drop any row with a
    # missing value (4,905 country-years), one panel per cause vs HDI.
    plot = pd.concat(
        [df[["GNI_per_capita", "HDI", "LifeExpectancy"]], death_ratios(df)],
        axis=1,
    ).dropna()

    fig, axes = plt.subplots(3, 3, figsize=(12, 10), sharex=True)
    for ax, cause in zip(axes.flat, CAUSES):
        x = plot["HDI"].to_numpy()
        y = plot[cause].to_numpy()
        ax.scatter(x, y, s=6, alpha=0.35, color=POINT, linewidths=0)
        # Ordinary least squares, as in the notebook's regplot, but drawn
        # only where the fitted share is >= 0 (clipped, not extrapolated
        # into impossible negative shares).
        slope, intercept = np.polyfit(x, y, 1)
        xs = np.linspace(x.min(), x.max(), 200)
        ys = slope * xs + intercept
        keep = ys >= 0
        ax.plot(xs[keep], ys[keep], color=TREND, lw=1.8)
        ax.set_ylim(0, y.max() * 1.05)
        ax.set_title("\n".join(textwrap.wrap(cause, 30)), fontsize=11)
        ax.tick_params(labelsize=9)
        ax.grid(alpha=0.25)
    for ax in axes[-1]:
        ax.set_xlabel("Human Development Index (HDI)", fontsize=10)
    for ax in axes[:, 0]:
        ax.set_ylabel("Death ratio\n(share of deaths among\nthe nine selected causes)",
                      fontsize=10)
    fig.suptitle("Death Ratios vs HDI", fontsize=17, fontweight="bold", y=0.98)
    fig.text(
        0.5, 0.015,
        f"Each point is one country-year, 1990-2019 pooled (n = {len(plot):,} after dropping rows with missing "
        "indicators; countries contribute up to 30 correlated points).\n"
        "Y-axes have free scales, so panel heights are not comparable. Red lines are linear fits, "
        "clipped at a death ratio of 0; they are visual summaries, not models of the share.",
        ha="center", fontsize=9.5, color=INK,
    )
    fig.tight_layout(rect=(0, 0.045, 1, 0.96))
    out = ASSETS / "death-ratios-vs-hdi.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"facet: n={len(plot)} -> {out.name}")
    return out


# --------------------------------------------------------------- ranking
def make_ranking(df: pd.DataFrame) -> Path:
    # Question3.ipynb: 2019 only; reference ratio = mean 2019 death ratio
    # of the five longest-lived countries after excluding Monaco (Japan,
    # Switzerland, Singapore, South Korea, Italy); rank every other
    # country/territory by Euclidean distance to that reference.
    d19 = df[df["Year"] == 2019].copy()
    ratios = death_ratios(d19)
    by_life = d19.sort_values("LifeExpectancy", ascending=False)
    reference_rows = by_life.iloc[1:6]  # skip Monaco, as in the notebook
    reference = ratios.loc[reference_rows.index].mean()
    d19["Distance"] = np.sqrt(((ratios - reference) ** 2).sum(axis=1))
    ranked = d19.drop(index=reference_rows.index).sort_values("Distance")

    # Spearman correlations on complete cases, as in the notebook.
    complete = ranked.dropna(subset=["HDI", "LifeExpectancy", "Distance"])
    rho_hdi = complete["Distance"].corr(complete["HDI"], method="spearman")
    rho_life = complete["Distance"].corr(complete["LifeExpectancy"],
                                          method="spearman")

    closest = ranked.head(10).iloc[::-1]   # smallest at the top
    farthest = ranked.tail(10)             # largest at the top
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.8), sharex=True)
    for ax, part, color, title in [
        (axes[0], closest, CLOSE, "Closest to the reference ratio"),
        (axes[1], farthest, FAR, "Farthest from the reference ratio"),
    ]:
        bars = ax.barh(part["Country/Territory"], part["Distance"], color=color)
        ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=9)
        ax.set_title(title, fontsize=12)
        ax.set_xlim(0, ranked["Distance"].max() * 1.18)
        ax.tick_params(labelsize=10)
        ax.grid(axis="x", alpha=0.25)
        ax.set_axisbelow(True)
    for ax in axes:
        ax.set_xlabel("Euclidean distance to the reference death ratio\n"
                      "(dimensionless; 0 = identical mix of causes)", fontsize=10)
    ref_names = ", ".join(reference_rows["Country/Territory"])
    fig.suptitle("How far each country's 2019 death ratio sits from the "
                 "longest-lived countries' mix",
                 fontsize=15, fontweight="bold", y=0.98)
    caption = (
        f"Reference ratio: mean 2019 death ratio of {ref_names} (Monaco excluded, as in "
        f"Question3.ipynb); those five are not ranked. {len(ranked)} countries/territories "
        "ranked; only the 10 closest and 10 farthest are shown. "
        f"Distance vs HDI: Spearman rho = {rho_hdi:.3f}; vs life expectancy: "
        f"rho = {rho_life:.3f} (n = {len(complete)} complete cases; negative because "
        "smaller distance means closer to the reference). The reference was chosen by "
        "life expectancy, so the life-expectancy correlation is partly circular; it is "
        "an empirical benchmark, not an ideal ratio."
    )
    fig.text(0.5, 0.012, "\n".join(textwrap.wrap(caption, 148)),
             ha="center", va="bottom", fontsize=9.5, color=INK)
    fig.tight_layout(rect=(0, 0.11, 1, 0.94))
    out = ASSETS / "reference-ratio-distance-ranking.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"ranking: n={len(ranked)} closest={ranked.iloc[0]['Country/Territory']} "
          f"({ranked.iloc[0]['Distance']:.3f}) farthest={ranked.iloc[-1]['Country/Territory']} "
          f"({ranked.iloc[-1]['Distance']:.3f}) rho_hdi={rho_hdi:.3f} rho_life={rho_life:.3f} "
          f"-> {out.name}")
    return out


# ----------------------------------------------------------------- elbow
ELBOW_CAPTION = (
    "Best K-nearest-neighbors model at each subset size, searching every subset of the "
    "nine causes (Question1.ipynb). MSE is in-sample: each model is fit and evaluated "
    "on the same data after the subset search, so the depth of the elbow is optimistic; "
    "the shape is the result. Minima at 6 causes (GNI per capita), 6 (HDI) and 5 (life "
    "expectancy). MSE units: (GNI per capita)^2, HDI^2 and (years)^2 respectively. "
    "Exported from the figure saved in Question1.ipynb; see assets/README.md."
)


def make_elbow_export() -> Path:
    """Export the elbow figure saved in Question1.ipynb, caption added.

    The notebook cell is found by its title text rather than a fixed cell
    index, so inserting cells above it does not break the export.
    """
    notebook = json.loads(Q1_PATH.read_text())
    png = None
    for cell in notebook["cells"]:
        source = "".join(cell.get("source", []))
        if "Best Model MSE vs. Number of Features" not in source:
            continue
        for output in cell.get("outputs", []):
            if "image/png" in output.get("data", {}):
                png = base64.b64decode(output["data"]["image/png"])
    if png is None:
        raise SystemExit("saved elbow figure not found in Question1.ipynb")

    tmp = ASSETS / ".elbow-saved.png"
    tmp.write_bytes(png)
    image = plt.imread(tmp)
    height, width = image.shape[:2]
    fig = plt.figure(figsize=(width / 100, height / 100 + 2.1))
    ax = fig.add_axes((0, 2.1 / (height / 100 + 2.1), 1,
                       (height / 100) / (height / 100 + 2.1)))
    ax.imshow(image)
    ax.axis("off")
    fig.text(0.5, 0.012, "\n".join(textwrap.wrap(ELBOW_CAPTION, 92)),
             ha="center", va="bottom", fontsize=10)
    out = ASSETS / "mse-vs-num-features.png"
    fig.savefig(out, dpi=100)
    plt.close(fig)
    tmp.unlink()
    print(f"elbow: exported saved figure {width}x{height} -> {out.name}")
    return out


def make_elbow_rerun(df: pd.DataFrame) -> Path:
    """Re-run Question 1's original subset search and redraw the elbow.

    Mirrors the notebook exactly (renormalized subsets, 5-fold grid search
    over scaler/n_neighbors/metric, in-sample MSE of the refit best
    model, best subset per size chosen by in-sample R^2). Slow: the
    notebook warns it took over thirty minutes on a desktop. Requires
    scikit-learn. Values may differ slightly from the saved figure if
    library versions change tie-breaking.
    """
    from itertools import combinations

    from sklearn.metrics import mean_squared_error, r2_score
    from sklearn.model_selection import GridSearchCV
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    targets = ["GNI_per_capita", "LifeExpectancy", "HDI"]
    rows = []
    for target in targets:
        for k in range(1, 10):
            for combo in combinations(CAUSES, k):
                subset = df[list(combo) + ["Total Chronic Deaths", target]].dropna()
                X = subset[list(combo)].div(subset[list(combo)].sum(axis=1), axis=0)
                y = subset[target]
                grid = GridSearchCV(
                    Pipeline([("scaler", StandardScaler()),
                              ("knn", KNeighborsRegressor())]),
                    {"scaler__with_mean": [True, False],
                     "scaler__with_std": [True, False],
                     "knn__n_neighbors": range(1, 100, 5),
                     "knn__metric": ["euclidean", "manhattan", "minkowski"]},
                    cv=5, scoring="neg_mean_squared_error", n_jobs=-1)
                grid.fit(X, y)
                pred = grid.predict(X)
                rows.append({"Target": target, "Num Features": k,
                             "MSE": mean_squared_error(y, pred),
                             "R2": r2_score(y, pred)})
    results = pd.DataFrame(rows)
    best = (results.sort_values(["Target", "Num Features", "R2"],
                                 ascending=[True, True, False])
            .groupby(["Target", "Num Features"], as_index=False).first())

    fig, axes = plt.subplots(3, 1, figsize=(8, 15), sharex=True)
    for ax, target in zip(axes, sorted(best["Target"].unique())):
        part = best[best["Target"] == target]
        ax.plot(part["Num Features"], part["MSE"], marker="o", linestyle="-")
        ax.set_title(f"Best Model MSE vs. Number of Features for {target}")
        ax.set_xlabel("Number of Features")
        ax.set_ylabel("Mean Squared Error (in-sample)")
        ax.grid(True)
    fig.tight_layout()
    out = ASSETS / "mse-vs-num-features.png"
    fig.savefig(out, dpi=100)
    plt.close(fig)
    print(f"elbow: re-ran subset search -> {out.name}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rerun-elbow", action="store_true",
                        help="re-run the original subset search instead of "
                             "exporting the saved elbow figure (slow, "
                             "needs scikit-learn)")
    args = parser.parse_args()
    df = load()
    make_facet(df)
    make_ranking(df)
    if args.rerun_elbow:
        make_elbow_rerun(df)
    else:
        make_elbow_export()


if __name__ == "__main__":
    main()
