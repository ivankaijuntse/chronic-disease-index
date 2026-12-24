# Reproducing this project

Setup and run-order detail relocated from the root README (board #353) so
the README can lead with the question, the visuals, and the findings. The
root [`README.md`](../README.md) keeps the accuracy caveats; this document
is the operational companion for anyone who wants to rerun the notebooks
or regenerate the headline visuals.

## Regenerating the headline visuals

The three images in [`../assets/`](../assets/) are generated, not
hand-edited. From the repository root:

```sh
python3 assets/make_visuals.py
```

Dependencies and per-image provenance are documented in
[`../assets/README.md`](../assets/README.md), including the one deliberate
fix to the Figure 1 trend lines (clipped at a death ratio of 0) and the
slow `--rerun-elbow` option for Figure 3.

## Regenerating the interactive site data

[`index.html`](index.html) (one visualization per project question,
Q1–Q4) reads generated data from `data.js`; do not edit that file by
hand. From the repository root:

```sh
python3 docs/make_site_data.py
python3 docs/test_site_data.py
```

The generator is standard-library only: Q1–Q3 are computed from
`merged-df.csv` with the notebooks' definitions (Q1 indicator bins
over the 4,905 complete country-years, Q2's exact group definitions,
Q3's 2019 reference ratio and 179-country ranking), while Q4's
linear/KNN MSE values are transcribed from `Question4.ipynb`'s saved
outputs, since the notebook saved errors but not predictions. The
tests pin the generated data to the README/notebook values.

## Setup

The notebooks were created with Python 3.12 (notebook metadata records 3.12.11) and Jupyter. There is no pinned requirements file, so package versions are not fixed. From the project directory, create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# macOS or Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
python -m pip install jupyterlab kagglehub matplotlib numpy pandas scipy scikit-learn seaborn
```

Then launch JupyterLab:

```bash
jupyter lab
```

## Recommended run order

The notebooks expect the CSV files in their own working directory, so run them from inside `DATASCI-112 Final Project/DATASCI-112 Final Project/`, not from the repository root.

To reproduce the full data-preparation workflow:

1. Run `Cleaned Data.ipynb`. This requires internet access for the Kaggle download and uses the included HDI CSV beside it. It regenerates `merged-df.csv`.
2. Run `Question1.ipynb` independently. It downloads and prepares its own source data and also needs the HDI CSV beside it.
3. Run `Question2.ipynb`, `Question3.ipynb`, and `Question4.ipynb` in any order; each reads `merged-df.csv`. Note that `Question4.ipynb` also calls the `kagglehub` download (the downloaded path is unused), so it still needs internet access and `kagglehub` installed as written.

The saved outputs can also be reviewed without rerunning the notebooks. Some searches are intentionally expensive:

- The exhaustive feature search in Question 1 may take more than 30 minutes.
- The tuning step in Question 2 is also slow.
- `Cleaned Data.ipynb` contains a stale saved `NameError` from an out-of-order execution. Running the notebook from the first cell resolves it because `df_hdi` is defined immediately beforehand.
