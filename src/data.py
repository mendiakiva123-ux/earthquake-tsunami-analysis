"""Data loading and cleaning for the NOAA/NCEI tsunami events dataset.

The raw export uses the literal string "Nan" wherever a space belongs
(e.g. ``EarthquakeNanMagnitude``, ``PAPUANanNEWNanGUINEA``), a quirk of the
source file. Cleaning normalises column names and text values, coerces
numeric fields, and derives a few analysis-ready columns.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

# NCEI event-validity codes: -1 erroneous, 0 seiche, 1 very doubtful,
# 2 questionable, 3 probable, 4 definite tsunami.
VALIDITY_LABELS = {
    -1: "Erroneous entry",
    0: "Seiche / inland water disturbance",
    1: "Very doubtful tsunami",
    2: "Questionable tsunami",
    3: "Probable tsunami",
    4: "Definite tsunami",
}

# NCEI cause codes for the tsunami-generating event.
CAUSE_LABELS = {
    0: "Unknown",
    1: "Earthquake",
    2: "Questionable earthquake",
    3: "Earthquake and landslide",
    4: "Volcano and earthquake",
    5: "Volcano",
    6: "Volcano and landslide",
    7: "Landslide",
    8: "Meteorological",
    9: "Explosion",
    10: "Astronomical tide",
    11: "Seiche",
}

RENAME = {
    "Sr.no": "event_id",
    "Year": "year",
    "Mo": "month",
    "Dy": "day",
    "Tsunami Event Validity": "validity_code",
    "Tsunami Cause Code": "cause_code",
    "Earthquake Magnitude": "earthquake_magnitude",
    "Country": "country",
    "Location Name": "location",
    "Latitude": "latitude",
    "Longitude": "longitude",
    "Maximum Water Height (m)": "max_water_height_m",
    "Number of Runups": "runups",
    "Tsunami Intensity": "tsunami_intensity",
    "Deaths": "deaths",
    "Total Deaths": "total_deaths",
    "Total Missing": "total_missing",
    "Total Injuries": "total_injuries",
    "Total Damage ($Mil)": "total_damage_usd_m",
    "Total Houses Destroyed": "total_houses_destroyed",
}

NUMERIC_COLUMNS = [
    "year", "month", "day", "validity_code", "cause_code",
    "earthquake_magnitude", "latitude", "longitude",
    "max_water_height_m", "runups", "tsunami_intensity",
    "deaths", "total_deaths", "total_missing", "total_injuries",
    "total_damage_usd_m", "total_houses_destroyed",
]


def _clean_name(name: str) -> str:
    return name.replace("Nan", " ").strip()


def _clean_text(value: object) -> object:
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value.replace("Nan", " ")).strip().title()
    return value


def load_events(path: str | Path) -> pd.DataFrame:
    """Load the raw CSV and return a cleaned, analysis-ready DataFrame."""
    df = pd.read_csv(path, low_memory=False)
    df.columns = [_clean_name(c) for c in df.columns]
    df = df.rename(columns=RENAME)

    keep = [c for c in RENAME.values() if c in df.columns]
    df = df[keep].copy()

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in ("country", "location"):
        if col in df.columns:
            df[col] = df[col].map(_clean_text)

    df["validity"] = df["validity_code"].map(VALIDITY_LABELS)
    df["cause"] = df["cause_code"].map(CAUSE_LABELS)
    df["decade"] = (df["year"] // 10 * 10).astype("Int64")
    df["magnitude_bin"] = pd.cut(
        df["earthquake_magnitude"],
        bins=[0, 6.0, 6.9, 7.4, 7.9, 8.4, 10],
        labels=["<6.0", "6.0-6.9", "7.0-7.4", "7.5-7.9", "8.0-8.4", "8.5+"],
    )
    return df.sort_values(["year", "month", "day"]).reset_index(drop=True)


def confirmed_events(df: pd.DataFrame) -> pd.DataFrame:
    """Probable or definite tsunamis only (validity code >= 3)."""
    return df[df["validity_code"] >= 3].copy()


def data_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Missing-value share per column, worst first."""
    report = (
        df.isna().mean().mul(100).round(1).rename("missing_pct").reset_index()
        .rename(columns={"index": "column"})
        .sort_values("missing_pct", ascending=False)
    )
    return report
