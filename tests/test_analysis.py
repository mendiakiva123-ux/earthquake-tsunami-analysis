"""Unit tests for cleaning and analysis. Run: python -m unittest discover -s tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import analysis
from src.data import confirmed_events, load_events

DATA = Path(__file__).resolve().parent.parent / "data" / "tsunamis.csv"


class TestCleaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df_all = load_events(DATA)
        cls.df = confirmed_events(cls.df_all)

    def test_raw_row_count(self):
        self.assertEqual(len(self.df_all), 1443)

    def test_nan_artifact_removed_from_text(self):
        self.assertFalse(self.df_all["country"].str.contains("Nan").any())
        self.assertIn("Papua New Guinea", set(self.df_all["country"]))

    def test_confirmed_filter(self):
        self.assertTrue((self.df["validity_code"] >= 3).all())
        self.assertEqual(len(self.df), 938)

    def test_year_range(self):
        self.assertEqual(self.df["year"].min(), 1900)
        self.assertEqual(self.df["year"].max(), 2023)

    def test_magnitude_is_numeric_and_sane(self):
        mag = self.df["earthquake_magnitude"].dropna()
        self.assertTrue(mag.between(3, 10).all())
        self.assertEqual(mag.max(), 9.5)


class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = confirmed_events(load_events(DATA))

    def test_top_country_is_japan(self):
        countries = analysis.top_countries(self.df)
        self.assertEqual(countries.iloc[0]["country"], "Japan")
        self.assertEqual(countries.iloc[0]["events"], 166)

    def test_magnitude_height_correlation_positive(self):
        rel = analysis.magnitude_relationships(self.df)
        height = rel[rel["outcome"].str.contains("water height")].iloc[0]
        self.assertGreater(height["spearman_rho"], 0.3)
        self.assertLess(height["p_value"], 0.001)

    def test_decades_cover_full_range(self):
        decades = analysis.events_per_decade(self.df)
        self.assertEqual(decades["events"].sum(), len(self.df))

    def test_headline_numbers_consistent(self):
        headline = analysis.headline_numbers(load_events(DATA), self.df)
        self.assertEqual(headline["confirmed_events"], 938)
        self.assertGreater(headline["top5_death_share_pct"], 50)


if __name__ == "__main__":
    unittest.main()
