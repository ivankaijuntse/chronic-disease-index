# Chronic-Disease Death Ratios and Human Development

**DATASCI 112 Final Project**

How a country dies changes with how developed it is. In this dataset, longer-lived, higher-HDI societies record a larger share of their selected-cause deaths from Alzheimer's disease and other dementias, Parkinson's disease, and neoplasms (cancers), while lower-HDI societies record a much larger share from HIV/AIDS and cirrhosis and other chronic liver diseases. This project asks whether that *composition* of deaths — not how many people die, but what the deaths are distributed among — carries a measurable signal of national development.

It combines country-level cause-of-death data with Human Development Index (HDI), life expectancy, and gross national income (GNI) per capita, then applies regression, classification, and distance-based analysis. The merged dataset covers **184 countries/territories, 1990–2019, in 5,520 country-year rows**; the effective sample in each analysis is smaller after rows with missing indicators are dropped (see [Data](#data-sources-and-the-merged-dataset)).

## How to read this README

- **Just the story:** the three visuals below, then
  [Interpretation and limitations](#interpretation-and-limitations) for
  what they do and do not show.
- **The numbers:** [Reported results](#reported-results), including which
  scores are in-sample and should not be read as held-out performance.
- **The data:** [Data sources and the merged dataset](#data-sources-and-the-merged-dataset).
- **Rerunning it:** [`docs/reproducing.md`](docs/reproducing.md) has the
  setup, notebook run order, and the known slow steps.
- **Exploring it interactively:** [`docs/index.html`](docs/index.html)
  is a dependency-free static page with one interactive visualization
  per project question — Q1 mean share by development-indicator bin
  (cause and indicator controls), Q2 mean share by development group,
  Q3 the 2019 reference-ratio distance ranking (closest/farthest,
  count control), and Q4 linear-vs-KNN 2019 prediction error
  (holdout/cross-validation toggle) — each with tooltips, a data
  table, its finding, and its caveats. It can be opened directly in a
  browser or served from `docs/` by GitHub Pages once Pages is
  enabled for that folder. Its shares are composition among the nine
  selected causes, not risk; regenerate its data with
  `python3 docs/make_site_data.py` and check it against the reported
  values with `python3 docs/test_site_data.py`.

Two terms recur throughout. **HDI** (Human Development Index) is the
UNDP's composite of life expectancy, education, and income, scaled from
0 to 1. A **death ratio** here is not a mortality rate: it is one cause's
share of deaths among the nine selected causes, defined in
[What is the death ratio?](#what-is-the-death-ratio) — so a rising ratio
can mean other causes fell, not that this cause became more deadly.

## The three visuals that carry the project

The three headline results are embedded below as images from [`assets/`](assets/) (regenerate them with `python3 assets/make_visuals.py`; see [`assets/README.md`](assets/README.md) for how each is made). Each section also links to the notebook where the result can be seen in full. All notebooks live in [`DATASCI-112 Final Project/DATASCI-112 Final Project/`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/).

### 1. Death ratios vs. HDI — the whole thesis in one grid

*Where: the 3×3 scatter facet titled "Death Ratios vs HDI" in [`Question1.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question1.ipynb) (the notebook also has the same grid against GNI per capita and against life expectancy).*

![3×3 grid of scatter plots, one panel per cause, each plotting that cause's death ratio (share of deaths among the nine selected causes) against HDI for pooled country-years 1990–2019, with a linear trend line per panel](assets/death-ratios-vs-hdi.png)

*Figure 1: Death ratio vs. HDI by cause (n = 4,905 pooled country-years, 1990–2019). Alzheimer's/dementia, Parkinson's, and neoplasm shares rise with HDI; HIV/AIDS and cirrhosis shares fall; cardiovascular, diabetes, and chronic kidney shares are roughly flat. Y-axes have free scales and start at 0; trend lines are clipped at 0 instead of extrapolating to negative shares. Shares are among nine selected causes, not individual risk.*

Each of the nine panels plots one cause's death ratio — its share of deaths among the nine selected causes, defined below — against HDI, pooling country-years from 1990–2019 (about 4,905 points per panel after dropping rows with missing indicators), with a linear regression line per panel. Read across the grid and the pattern is systematic: the Alzheimer's/dementia, Parkinson's, and neoplasm shares rise with HDI, the HIV/AIDS and cirrhosis shares fall, and the cardiovascular, diabetes, and chronic kidney shares are roughly flat. That is the project's core concept in one figure: as development rises, the mix of causes shifts toward diseases of old age and away from HIV/AIDS and liver disease.

Read it with its limits in mind: the points are pooled country-years, so each country contributes up to 30 correlated points; the y-axes have free scales, so panel heights are not comparable (Parkinson's share tops out around 0.021, cardiovascular around 0.78); and the straight regression lines are only a visual summary — in the embedded figure they are clipped at 0 rather than extrapolating to impossible negative shares (the notebook original extrapolates), and either way they hide obvious nonlinearity. The ratios are shares among nine causes, not individual risk.

### 2. Distance from a reference ratio — measuring every country against the longest-lived

*Where: the reference-ratio and ranking tables in [`Question3.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question3.ipynb); the chart below renders that ranking (previously a table only).*

![Horizontal bar chart ranking countries by Euclidean distance from the reference death ratio in 2019, showing the 10 closest countries (Australia closest) and the 10 farthest (Lesotho farthest)](assets/reference-ratio-distance-ranking.png)

*Figure 2: Euclidean distance from the reference ratio in 2019 — the 10 closest and 10 farthest of 179 ranked countries/territories. The reference is the mean 2019 death ratio of Japan, Switzerland, Singapore, South Korea, and Italy, so it is an empirical benchmark chosen by life expectancy, not a neutral or "ideal" ratio; its life-expectancy correlation (Spearman ρ = −0.648; ρ = −0.568 vs. HDI) is therefore partly circular.*

Question 3 builds an empirical reference ratio: the mean 2019 death ratio of Japan, Switzerland, Singapore, South Korea, and Italy (Monaco was excluded because its small population could make its ratio unusually variable). For example, the reference assigns about 0.379 to neoplasms, 0.371 to cardiovascular diseases, 0.096 to Alzheimer's disease and other dementias, and 0.0009 to HIV/AIDS. Every country's 2019 ratio is then ranked by its Euclidean distance to that reference. The closest countries are Australia, Luxembourg, Belgium, Norway, and France; the farthest are Lesotho, Mozambique, Equatorial Guinea, Eswatini, and South Africa. The distance correlates with HDI at Spearman $\rho=-0.568$ and with life expectancy at $\rho=-0.648$ (negative because smaller distance means closer to the reference). The concept: how a country dies, compared with how the longest-lived countries die, by itself orders countries by development. The caveat is built in — the reference countries were chosen by life expectancy, so the life-expectancy correlation is partly circular, and the reference is an empirical benchmark, not a neutral or "ideal" ratio.

### 3. How many causes does the model need? The error elbow

*Where: the three-panel line chart "Best Model MSE vs. Number of Features" in [`Question1.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question1.ipynb).*

![Three-panel line chart of best KNN model mean squared error versus number of causes used (1 to 9), one panel each for GNI per capita, HDI, and life expectancy, with error falling steeply then flattening around five to six causes](assets/mse-vs-num-features.png)

*Figure 3: Best KNN model MSE vs. number of causes, by target. Error bottoms out at 6 causes for GNI per capita, 6 for HDI, and 5 for life expectancy, then flattens or worsens slightly. The MSE values are in-sample (fit and evaluated on the same data after searching many subsets), so their depth is optimistic; the elbow's shape is the defensible claim.*

For each target (GNI per capita, HDI, life expectancy), Question 1 searches subsets of the nine causes of every size from 1 to 9 and plots the best K-nearest-neighbors (KNN) model's mean squared error (MSE) against the number of causes used. Error falls steeply as causes are added, reaches its minimum at 6 causes for GNI per capita, 6 for HDI, and 5 for life expectancy, and then flattens or worsens slightly. The concept: five or six causes carry nearly all of the predictive signal, and the rest add little. The defensible claim is the elbow's shape; the MSE values themselves are in-sample (the models are fit and evaluated on the same data, after searching many subsets), so their depth is optimistic — see [Interpretation and limitations](#interpretation-and-limitations).

## Project goals

The notebooks address four questions:

1. Can a country's chronic-disease death ratio predict HDI, life expectancy, or GNI per capita?
2. How does the ratio vary across development, life-expectancy, and income groups, and can it predict those groups?
3. How far is each country's ratio from an empirical reference ratio, and does that distance correlate with development indicators?
4. Can historical country and development data predict a later chronic-disease death ratio?

## What is the death ratio?

For each country-year, the project selects nine causes of death (HIV/AIDS is included by the project's own definition of its cause set):

- Alzheimer's disease and other dementias
- Parkinson's disease
- Cardiovascular diseases
- Neoplasms
- Diabetes mellitus
- Chronic kidney disease
- Chronic respiratory diseases
- Cirrhosis and other chronic liver diseases
- HIV/AIDS

For disease $i$, its ratio is calculated as:

$$
r_i = \frac{\text{deaths from disease } i}{\text{total deaths across the nine selected causes}}
$$

Together, the nine values form a vector that sums to 1. This represents the distribution of deaths among the selected causes; it is not an individual person's probability of dying from a disease, nor a measure of disease incidence.

## Reported results

These figures come from the outputs saved in the notebooks. As noted under [limitations](#interpretation-and-limitations), the Question 1 and Question 2 scores are in-sample: after 5-fold grid-search tuning, the models are fit and then evaluated on the same data (in Question 2, literally `X_training = death_ratio` and `X_test = death_ratio`), so they are not held-out generalization estimates.

| Analysis | Method | Saved result |
| --- | --- | --- |
| Predicting development metrics (Q1) | Tuned K-nearest-neighbors regression with exhaustive feature-subset search | Best saved $R^2$: **0.892** for GNI per capita, **0.885** for HDI, and **0.880** for life expectancy (all-feature KNN alone: 0.580 GNI, 0.875 HDI, 0.861 life expectancy); best subsets use 6, 6, and 5 of the 9 causes |
| Predicting development groups (Q2) | Tuned K-nearest-neighbors classification | **92.33%** accuracy for the HDI-derived class, **85.61%** for life-expectancy bins, and **72.15%** for GNI groups (in-sample; see above) |
| Comparing countries with a reference ratio (Q3) | Euclidean distance and Spearman rank correlation, 2019 only | Distance correlated with HDI at $\rho=-0.568$ and life expectancy at $\rho=-0.648$; the sign is negative because smaller distance means closer to the reference |
| Predicting 2019 ratios (Q4) | Multi-output linear and KNN regression, trained on years before 2019 | KNN had lower single-year holdout MSE for the United States, Germany, Nigeria, and Thailand; cross-validation results were mixed |

Details behind the table:

- **Question 2 groups.** "Global North" means HDI $\geq 0.8$ and "Global South" means below that — metric-derived classes, not geographic definitions. Life-expectancy bins are $[0, 70, 79, 85]$, and the GNI groups use the quantile cut points $[0, 0.25, 0.5, 0.76, 1]$ as coded (0.76, not 0.75). Group comparisons of the ratio itself are reported for two of the nine causes, Alzheimer's disease and other dementias and HIV/AIDS: for example, the mean Alzheimer's share is 0.0625 in the high-life-expectancy group versus 0.0177 in the low group, and the mean HIV/AIDS share is 0.209 in the lowest GNI group versus 0.0071 in the highest.
- **Question 3 reference.** The reference ratio is the mean 2019 ratio for Japan, Switzerland, Singapore, South Korea, and Italy; Monaco was excluded because its small population could make its ratio unusually variable. Only 2019 complete cases are ranked.
- **Question 4 scope.** One model per country for the United States, Germany, Nigeria, and Thailand, trained on years before 2019 and tested on 2019, using country, year, and the contemporaneous 2019 GNI per capita, HDI, and life expectancy as features. It is a four-country, one-year backtest, not a forecast of an unseen future period.

## Repository contents

All notebooks and data files live in [`DATASCI-112 Final Project/DATASCI-112 Final Project/`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/). At the repository root, this README is joined by [`assets/`](assets/) (the headline visuals and how they are made) and [`docs/`](docs/) (reproduction notes and the interactive site).

| File | Purpose |
| --- | --- |
| [`Cleaned Data.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Cleaned%20Data.ipynb) | Downloads the cause-of-death data, selects the nine causes, reshapes the development indicators, merges the sources on country name and year, and writes `merged-df.csv` |
| [`Question1.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question1.ipynb) | Uses KNN regression and feature-subset search to predict GNI per capita, HDI, and life expectancy from the death ratio; the only notebook with rendered charts |
| [`Question2.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question2.ipynb) | Compares ratios across metric-derived groups and trains KNN classifiers to predict those groups |
| [`Question3.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question3.ipynb) | Builds the empirical reference ratio, ranks countries by Euclidean distance, and compares the ranking with HDI and life expectancy |
| [`Question4.ipynb`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Question4.ipynb) | Compares linear regression and KNN for a 2019 multi-output prediction exercise |
| [`merged-df.csv`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/merged-df.csv) | Prepared analysis dataset: 5,520 country-year rows, 184 countries/territories, 1990–2019. The disease columns are raw death counts (the ratios are computed in the notebooks), plus `Total Chronic Deaths` (the sum of the nine selected causes only, not all chronic deaths), `GNI_per_capita`, `HDI`, and `LifeExpectancy` |
| [`Human Development Index - Full.csv`](DATASCI-112%20Final%20Project/DATASCI-112%20Final%20Project/Human%20Development%20Index%20-%20Full.csv) | Wide-format development dataset (195 rows, fields for 1990–2021 and HDI rank 2021) used to obtain HDI, life expectancy, and GNI per capita |

There is no requirements file or license in this repository; the only
tests are `docs/test_site_data.py`, which pins the interactive site's
generated data to the values reported above.

## Data sources and the merged dataset

- [Cause of Deaths around the World (Historical Data)](https://www.kaggle.com/datasets/iamsouravbanerjee/cause-of-deaths-around-the-world/data), downloaded in the notebooks with `kagglehub`. The download is unpinned — the code fetches the latest version (the saved output shows version 3) — so rerunning may not reproduce the saved numbers exactly if the dataset changes. The repository does not document the underlying source of the cause-of-death data beyond this Kaggle mirror.
- [UNDP Human Development Index data](https://hdr.undp.org/data-center/human-development-index). The included `Human Development Index - Full.csv` contains UNDP-style development fields, but its exact original download URL and version were not recorded in the project.

The two sources are merged on country name and year in `Cleaned Data.ipynb`. In the resulting `merged-df.csv`, 615 of the 5,520 rows are missing at least one indicator and are dropped in the Question 1-style analyses, so the effective sample is smaller than 184 countries/territories × 30 years (and Question 3 further restricts to 2019 complete cases). The unit and vintage of GNI per capita (for example, PPP versus current US dollars) are not documented anywhere in the repository.

## Reproducing the analysis

The saved notebook outputs can be reviewed without rerunning anything.
To rerun the project — environment setup, the notebook run order, which
steps need internet access, and which searches are intentionally slow
(the Question 1 feature search can take more than 30 minutes) — see
[`docs/reproducing.md`](docs/reproducing.md). In short: Python 3.12 with
Jupyter, no pinned requirements file, and notebooks run from inside
`DATASCI-112 Final Project/DATASCI-112 Final Project/` so the CSV files
beside them are found.

## Methods and tools

- Data cleaning and reshaping: pandas, NumPy
- Visualization: Matplotlib, Seaborn (only `Question1.ipynb` contains plotting code; Questions 2–4 report tables and metrics)
- Regression: linear regression, KNN regression, multi-output regression
- Classification and exploratory grouping: KNN classification across the metric-derived groups defined above
- Model selection: 5-fold cross-validation, grid search, exhaustive feature-subset search
- Comparison and ranking: Euclidean distance, Spearman rank correlation

## Interpretation and limitations

This is an exploratory, country-level analysis, not a causal or clinical model.

- The ratio captures the relative composition of deaths among nine selected causes, not disease incidence, individual risk, or healthcare quality by itself. Because the nine shares sum to 1, a rise in one share mechanically lowers others.
- Country age structure, population size, reporting quality, and differences in coding practices are not directly controlled.
- Rows with missing indicators are dropped in several analyses (615 of 5,520 rows in `merged-df.csv`), and Question 3 uses 2019 complete cases only.
- The HDI-based "Global North/South" labels in Question 2 are metric-derived classes, not geographic definitions.
- The Question 1 and Question 2 scores are in-sample: after 5-fold grid-search tuning, the models are fit and evaluated on the same data, and Question 1's best subsets are selected from many candidates, so the reported $R^2$, accuracies, and MSE values overstate held-out performance. Repeated country-year observations also mean the same country appears in both training and validation folds during cross-validation.
- The Question 3 reference ratio is chosen using life expectancy, so its association with life expectancy is partly circular.
- Question 4 is a four-country, one-year backtest using contemporaneous 2019 indicators, not a production forecast of an unseen future period.
- Reproducibility risks are data and package drift rather than randomness: the Kaggle download is unpinned, the HDI CSV's exact source and version were not recorded, and package versions are not pinned. As coded, the KNN models and 5-fold cross-validation involve no random splitting or shuffling, so they are deterministic given the same data and library versions.

The results should therefore be read as evidence of association and predictive signal within this dataset, not proof that the death ratio causes or fully measures human development.
