#!/usr/bin/env python3
"""Tests for docs/make_site_data.py (board #397).

Pins the site data to the values reported in the README/notebooks so a
regeneration that drifts from them fails loudly. Standard library
only, run from the repository root:

    python3 -m unittest docs.test_site_data
    # or: python3 docs/test_site_data.py
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_site_data as site  # noqa: E402


class SiteDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = site.build(site.load_rows(site.DEFAULT_CSV))

    def test_q1_bins_cover_complete_cases(self):
        self.assertEqual(self.data["q1"]["n"], 4905)
        for indicator in self.data["q1"]["indicators"]:
            self.assertEqual(
                sum(b["n"] for b in indicator["bins"]), 4905,
                indicator["key"])

    def test_q1_alzheimer_share_rises_hiv_falls_with_hdi(self):
        hdi = self.data["q1"]["indicators"][0]["bins"]
        self.assertLess(hdi[0]["means"][0], hdi[-1]["means"][0])
        self.assertGreater(hdi[0]["means"][8], hdi[-1]["means"][8])

    def test_q2_group_means_match_readme(self):
        groupings = {g["key"]: g for g in self.data["q2"]["groupings"]}
        for grouping in groupings.values():
            self.assertEqual(sum(g["n"] for g in grouping["groups"]), 4905)
        life = groupings["life"]["groups"]
        # README: mean Alzheimer's share 0.0625 high vs 0.0177 low.
        self.assertAlmostEqual(life[2]["means"][0], 0.0625, places=3)
        self.assertAlmostEqual(life[0]["means"][0], 0.0177, places=3)
        gni = groupings["gni"]["groups"]
        # README: mean HIV/AIDS share 0.209 lowest GNI vs 0.0071 highest.
        self.assertAlmostEqual(gni[0]["means"][8], 0.209, places=3)
        self.assertAlmostEqual(gni[3]["means"][8], 0.0071, places=3)
        hdi = groupings["hdi"]["groups"]
        self.assertEqual([g["n"] for g in hdi], [3712, 1193])

    def test_q3_reference_and_ranking_match_notebook(self):
        q3 = self.data["q3"]
        # Question3.ipynb reference ratio.
        self.assertAlmostEqual(q3["reference"][3], 0.378563, places=5)
        self.assertAlmostEqual(q3["reference"][2], 0.371189, places=5)
        self.assertAlmostEqual(sum(q3["reference"]), 1.0, places=5)
        self.assertEqual(len(q3["ranked"]), 179)
        self.assertEqual(q3["ranked"][0]["country"], "Australia")
        self.assertEqual(q3["ranked"][-1]["country"], "Lesotho")
        for country in q3["referenceCountries"]:
            self.assertNotIn(country,
                             [e["country"] for e in q3["ranked"]])

    def test_q4_knn_wins_holdout_cv_mixed(self):
        for country in self.data["q4"]["countries"]:
            self.assertLess(country["knn"]["holdout"],
                            country["linear"]["holdout"],
                            country["country"])
        cv_wins = [c["knn"]["cv"] < c["linear"]["cv"]
                   for c in self.data["q4"]["countries"]]
        self.assertEqual(sorted(cv_wins), [False, False, True, True])


if __name__ == "__main__":
    unittest.main()
