"""Analysis routines: trends, geography, magnitude relationships, extremes."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def events_per_decade(df: pd.DataFrame) -> pd.DataFrame:
    """Confirmed events and recorded deaths per decade."""
    grouped = df.groupby("decade", observed=True)
    out = pd.DataFrame({
        "events": grouped.size(),
        "events_with_magnitude": grouped["earthquake_magnitude"].count(),
        "median_magnitude": grouped["earthquake_magnitude"].median().round(2),
        "median_max_height_m": grouped["max_water_height_m"].median().round(2),
        "total_deaths_recorded": grouped["total_deaths"].sum(min_count=1),
    }).reset_index()
    return out


def top_countries(df: pd.DataFrame, n: int = 12) -> pd.DataFrame:
    """Countries ranked by confirmed-event count, with impact totals."""
    grouped = df.groupby("country")
    out = pd.DataFrame({
        "events": grouped.size(),
        "median_magnitude": grouped["earthquake_magnitude"].median().round(2),
        "max_water_height_m": grouped["max_water_height_m"].max().round(1),
        "total_deaths_recorded": grouped["total_deaths"].sum(min_count=1),
        "total_damage_usd_m": grouped["total_damage_usd_m"].sum(min_count=1).round(0),
    }).sort_values("events", ascending=False).head(n).reset_index()
    return out


def magnitude_relationships(df: pd.DataFrame) -> pd.DataFrame:
    """Spearman correlations between earthquake magnitude and outcomes.

    Spearman (rank) correlation is used because wave heights, deaths and
    damage are extremely right-skewed; a handful of mega-events would
    dominate a Pearson coefficient.
    """
    outcomes = {
        "max_water_height_m": "Maximum water height (m)",
        "total_deaths": "Total deaths (earthquake + tsunami)",
        "total_damage_usd_m": "Total damage (USD millions)",
        "total_houses_destroyed": "Houses destroyed",
    }
    rows = []
    for col, label in outcomes.items():
        sub = df[["earthquake_magnitude", col]].dropna()
        sub = sub[sub[col] > 0]
        rho, p_value = stats.spearmanr(sub["earthquake_magnitude"], sub[col])
        rows.append({
            "outcome": label,
            "n_events": len(sub),
            "spearman_rho": round(float(rho), 3),
            "p_value": float(p_value),
        })
    return pd.DataFrame(rows)


def magnitude_bins(df: pd.DataFrame) -> pd.DataFrame:
    """Median outcomes by earthquake-magnitude band."""
    grouped = df.groupby("magnitude_bin", observed=True)
    out = pd.DataFrame({
        "events": grouped.size(),
        "median_max_height_m": grouped["max_water_height_m"].median().round(2),
        "share_height_over_1m_pct": (
            grouped["max_water_height_m"].apply(lambda s: (s > 1).mean() * 100).round(1)
        ),
        "median_total_deaths": grouped["total_deaths"].median(),
    }).reset_index()
    return out


def extreme_events(df: pd.DataFrame, by: str, n: int = 10) -> pd.DataFrame:
    """Largest events by a chosen column, with the key fields for reporting."""
    cols = ["year", "country", "location", "earthquake_magnitude",
            "max_water_height_m", "total_deaths", "total_damage_usd_m"]
    return (
        df.nlargest(n, by)[cols]
        .assign(location=lambda d: d["location"].str.slice(0, 40))
        .reset_index(drop=True)
    )


def cause_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Share of confirmed events by generating cause."""
    counts = df["cause"].value_counts(dropna=False)
    out = counts.rename("events").reset_index().rename(columns={"index": "cause"})
    out["share_pct"] = (out["events"] / out["events"].sum() * 100).round(1)
    return out


def headline_numbers(df_all: pd.DataFrame, df: pd.DataFrame) -> dict:
    """Key figures quoted in the README, computed from the data itself."""
    deaths = df["total_deaths"].dropna()
    top5_share = deaths.nlargest(5).sum() / deaths.sum() * 100
    mag = df.dropna(subset=["earthquake_magnitude", "max_water_height_m"])
    strong = mag[mag["earthquake_magnitude"] >= 8.0]
    weak = mag[mag["earthquake_magnitude"] < 7.0]
    return {
        "raw_events": int(len(df_all)),
        "confirmed_events": int(len(df)),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "countries": int(df["country"].nunique()),
        "earthquake_caused_share_pct": round(
            float((df["cause_code"] == 1).mean() * 100), 1),
        "median_magnitude": round(float(df["earthquake_magnitude"].median()), 1),
        "max_magnitude": float(df["earthquake_magnitude"].max()),
        "median_max_height_m": round(float(df["max_water_height_m"].median()), 2),
        "events_with_deaths_recorded": int(deaths.shape[0]),
        "total_deaths_recorded": int(deaths.sum()),
        "top5_death_share_pct": round(float(top5_share), 1),
        "median_height_mag8plus_m": round(float(strong["max_water_height_m"].median()), 1),
        "median_height_mag_under7_m": round(float(weak["max_water_height_m"].median()), 2),
        "missing_magnitude_pct": round(float(df["earthquake_magnitude"].isna().mean() * 100), 1),
        "missing_height_pct": round(float(df["max_water_height_m"].isna().mean() * 100), 1),
        "missing_deaths_pct": round(float(df["total_deaths"].isna().mean() * 100), 1),
    }
