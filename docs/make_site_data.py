#!/usr/bin/env python3
"""Generate docs/data.js for the interactive site (board #397).

The site is organized around the project's four questions:

- Q1: mean death-ratio share per indicator bin (HDI, life expectancy,
  GNI per capita), pooled country-years with complete indicators.
  Binning keeps the payload small and avoids plotting 4,905 correlated
  country-year points per cause; the notebook scatter is Figure 1 in
  the README.
- Q2: mean share per development group, using Question2.ipynb's exact
  group definitions, plus its saved (in-sample) classifier accuracies.
- Q3: 2019 Euclidean distance from the reference ratio (mean ratio of
  Japan, Switzerland, Singapore, South Korea, and Italy), ranked,
  following Question3.ipynb (reference countries excluded from the
  ranking, rows missing HDI/life expectancy dropped).
- Q4: linear-regression vs KNN 2019 holdout and cross-validation MSE
  for the four Question4.ipynb countries. The notebook saved only MSE
  values, not predictions, so those saved numbers are transcribed
  below with their source; everything else is computed from
  merged-df.csv.

The death ratio is a composition share: deaths from one cause divided
by deaths across the nine selected causes. It is not a mortality rate
and not individual risk. See README.md, "What is the death ratio?".

Standard library only. Run from the repository root:

    python3 docs/make_site_data.py
"""

import csv
import json
import math
import statistics
import sys
from pathlib import Path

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

DEFAULT_CSV = (
    Path(__file__).resolve().parent.parent
    / "DATASCI-112 Final Project"
    / "DATASCI-112 Final Project"
    / "merged-df.csv"
)

# Question4.ipynb saved outputs (2019 holdout MSE and 5-fold CV MSE,
# mean +/- std), transcribed verbatim. Models were trained per country
# on years before 2019 with country, year, and the contemporaneous
# 2019 GNI per capita / HDI / life expectancy as features.
Q4_RESULTS = [
    {"country": "United States",
     "linear": {"holdout": 0.000011946, "cv": 0.000012190, "cvStd": 0.000008790},
     "knn": {"holdout": 0.000000228, "cv": 0.000014011, "cvStd": 0.000005990}},
    {"country": "Germany",
     "linear": {"holdout": 0.000030758, "cv": 0.000041236, "cvStd": 0.000042605},
     "knn": {"holdout": 0.000000458, "cv": 0.000052880, "cvStd": 0.000049984}},
    {"country": "Nigeria",
     "linear": {"holdout": 0.000002865, "cv": 0.000013593, "cvStd": 0.000015661},
     "knn": {"holdout": 0.000000553, "cv": 0.000012843, "cvStd": 0.000006756}},
    {"country": "Thailand",
     "linear": {"holdout": 0.000026465, "cv": 0.000222526, "cvStd": 0.000186996},
     "knn": {"holdout": 0.000003775, "cv": 0.000053758, "cvStd": 0.000036045}},
]

# Question2.ipynb saved in-sample accuracies (fit and evaluated on the
# same data); shown on the site only with that caveat attached.
Q2_ACCURACY = {"hdi": 0.923344, "life": 0.856065, "gni": 0.721509}

REFERENCE_COUNTRIES = ["Japan", "Switzerland", "Singapore",
                       "South Korea", "Italy"]


def _float(row, key):
    try:
        return float(row[key])
    except (KeyError, TypeError, ValueError):
        return None


def load_rows(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    cleaned = []
    for row in rows:
        try:
            total = float(row["Total Chronic Deaths"])
            counts = [float(row[cause]) for cause in CAUSES]
            year = int(row["Year"])
        except (KeyError, TypeError, ValueError):
            continue
        if total <= 0 or any(count < 0 for count in counts):
            continue
        # The total must be the sum of the nine selected causes only.
        if abs(sum(counts) - total) > 1.0:
            raise ValueError(
                f"Total Chronic Deaths != sum of nine causes for "
                f"{row.get('Country/Territory')} {year}"
            )
        cleaned.append(
            {
                "country": row["Country/Territory"],
                "year": year,
                "shares": [count / total for count in counts],
                "hdi": _float(row, "HDI"),
                "life": _float(row, "LifeExpectancy"),
                "gni": _float(row, "GNI_per_capita"),
            }
        )
    return cleaned


def _means(rows):
    return [round(statistics.fmean(r["shares"][i] for r in rows), 6)
            for i in range(len(CAUSES))]


def _binned(rows, key, edges):
    bins = []
    for lo, hi in zip(edges, edges[1:]):
        last = hi == edges[-1]
        members = [r for r in rows
                   if lo <= r[key] < hi or (last and r[key] == hi)]
        if members:
            bins.append({"lo": lo, "hi": hi, "n": len(members),
                         "means": _means(members)})
    return bins


def build_q1(rows):
    # Notebook analyses drop rows missing any indicator: 4,905 of 5,520.
    complete = [r for r in rows
                if None not in (r["hdi"], r["life"], r["gni"])]
    indicators = [
        {"key": "hdi", "label": "HDI", "format": "hdi",
         "bins": _binned(complete, "hdi",
                         [round(0.2 + 0.05 * i, 2) for i in range(17)])},
        {"key": "life", "label": "Life expectancy (years)", "format": "years",
         "bins": _binned(complete, "life", list(range(35, 91, 5)))},
        # GNI spans two orders of magnitude, so bins double each step.
        {"key": "gni", "label": "GNI per capita", "format": "gni",
         "bins": _binned(complete, "gni",
                         [400 * 2 ** i for i in range(10)])},
    ]
    return {"n": len(complete), "indicators": indicators}


def _quantile(sorted_values, q):
    # Linear interpolation, matching pandas/numpy default.
    pos = (len(sorted_values) - 1) * q
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_values[int(pos)]
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def build_q2(rows):
    complete = [r for r in rows
                if None not in (r["hdi"], r["life"], r["gni"])]
    gni_sorted = sorted(r["gni"] for r in complete)
    # Question2.ipynb uses quantile cut points [0, .25, .5, .76, 1]
    # (0.76 as coded, not 0.75).
    gni_edges = [_quantile(gni_sorted, q) for q in (0, 0.25, 0.5, 0.76, 1)]

    def groups(definitions):
        out = []
        for label, test in definitions:
            members = [r for r in complete if test(r)]
            out.append({"label": label, "n": len(members),
                        "means": _means(members)})
        return out

    def gni_group(index):
        lo, hi = gni_edges[index], gni_edges[index + 1]
        return lambda r: lo <= r["gni"] <= hi if index == 0 else lo < r["gni"] <= hi

    return {"n": len(complete), "groupings": [
        {"key": "hdi", "label": "HDI group", "accuracy": Q2_ACCURACY["hdi"],
         "definition": "“Global North” is HDI ≥ 0.8 and “Global South” "
                       "is below that — metric-derived classes, not "
                       "geographic definitions.",
         "groups": groups([
             ("Global South (HDI < 0.8)", lambda r: r["hdi"] < 0.8),
             ("Global North (HDI ≥ 0.8)", lambda r: r["hdi"] >= 0.8),
         ])},
        {"key": "life", "label": "Life-expectancy group",
         "accuracy": Q2_ACCURACY["life"],
         "definition": "Bins as coded in Question2.ipynb: Low ≤ 70, "
                       "Medium 70–79, High 79–85 years.",
         "groups": groups([
             ("Low (≤ 70 years)", lambda r: r["life"] <= 70),
             ("Medium (70–79 years)", lambda r: 70 < r["life"] <= 79),
             ("High (79–85 years)", lambda r: 79 < r["life"] <= 85),
         ])},
        {"key": "gni", "label": "GNI-per-capita group",
         "accuracy": Q2_ACCURACY["gni"],
         "definition": "Quantile groups as coded in Question2.ipynb "
                       "(cut points at the 0, 25th, 50th, 76th, and "
                       "100th percentiles).",
         "groups": groups([(f"Q{i + 1}", gni_group(i)) for i in range(4)])},
    ]}


def build_q3(rows):
    rows_2019 = [r for r in rows if r["year"] == 2019]
    by_country = {r["country"]: r for r in rows_2019}
    reference = _means([by_country[c] for c in REFERENCE_COUNTRIES])
    ranked = []
    for row in rows_2019:
        if row["country"] in REFERENCE_COUNTRIES:
            continue
        # All non-reference countries are ranked (179); HDI/life
        # expectancy are shown where available. The notebook's
        # Spearman correlations use the 175 complete cases.
        distance = math.sqrt(sum(
            (share - ref) ** 2 for share, ref in zip(row["shares"], reference)))
        ranked.append({"country": row["country"],
                       "distance": round(distance, 6),
                       "hdi": row["hdi"],
                       "life": None if row["life"] is None else round(row["life"], 1)})
    ranked.sort(key=lambda e: (e["distance"], e["country"]))
    return {"referenceCountries": REFERENCE_COUNTRIES,
            "reference": reference, "ranked": ranked}


def build(rows):
    return {"causes": CAUSES, "q1": build_q1(rows), "q2": build_q2(rows),
            "q3": build_q3(rows), "q4": {"countries": Q4_RESULTS}}


def main(argv):
    csv_path = Path(argv[1]) if len(argv) > 1 else DEFAULT_CSV
    out_path = Path(__file__).resolve().parent / "data.js"
    data = build(load_rows(csv_path))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    out_path.write_text(
        "// Generated by docs/make_site_data.py from merged-df.csv; do not edit.\n"
        "// Shares are composition among the nine selected causes, not risk.\n"
        f"window.SITE_DATA = {payload};\n",
        encoding="utf-8",
    )
    print(f"wrote {out_path} ({len(payload)} bytes, q1/q2 n={data['q1']['n']}, "
          f"q3 ranked={len(data['q3']['ranked'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
