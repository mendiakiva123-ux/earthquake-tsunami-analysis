"""Chart generation. Every figure is saved as a PNG under outputs/."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})
ACCENT = "#0b6e99"
ACCENT2 = "#c0392b"


def _save(fig: plt.Figure, out_dir: Path, name: str) -> Path:
    path = out_dir / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def events_per_decade_chart(decades: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(decades["decade"].astype(str), decades["events"], color=ACCENT)
    ax.set_title("Confirmed tsunami events per decade, 1900-2023")
    ax.set_xlabel("Decade")
    ax.set_ylabel("Events")
    for x, y in zip(decades["decade"].astype(str), decades["events"]):
        ax.text(x, y + 2, str(y), ha="center", fontsize=8)
    ax.set_ylim(0, decades["events"].max() * 1.15)
    return _save(fig, out_dir, "events_per_decade.svg")


def top_countries_chart(countries: pd.DataFrame, out_dir: Path) -> Path:
    data = countries.sort_values("events")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(data["country"], data["events"], color=ACCENT)
    ax.set_title("Countries with the most confirmed tsunami events")
    ax.set_xlabel("Events, 1900-2023")
    for y, x in zip(data["country"], data["events"]):
        ax.text(x + 1.5, y, str(x), va="center", fontsize=8)
    ax.set_xlim(0, data["events"].max() * 1.15)
    return _save(fig, out_dir, "top_countries.svg")


def magnitude_vs_height_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    sub = df.dropna(subset=["earthquake_magnitude", "max_water_height_m"])
    sub = sub[sub["max_water_height_m"] > 0]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.scatter(sub["earthquake_magnitude"], sub["max_water_height_m"],
               s=14, alpha=0.45, color=ACCENT, edgecolors="none")
    ax.set_yscale("log")
    ax.set_title("Earthquake magnitude vs. maximum water height")
    ax.set_xlabel("Earthquake magnitude")
    ax.set_ylabel("Maximum water height (m, log scale)")
    ax.axhline(1, color=ACCENT2, linestyle="--", linewidth=1)
    ax.text(0.99, 0.06, "1 m reference", transform=ax.transAxes,
            ha="right", fontsize=8, color=ACCENT2)
    return _save(fig, out_dir, "magnitude_vs_height.svg")


def magnitude_bins_chart(bins: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(bins["magnitude_bin"].astype(str), bins["median_max_height_m"],
           color=ACCENT)
    ax.set_title("Median maximum water height by magnitude band")
    ax.set_xlabel("Earthquake magnitude band")
    ax.set_ylabel("Median maximum water height (m)")
    for x, y in zip(bins["magnitude_bin"].astype(str),
                    bins["median_max_height_m"]):
        ax.text(x, y + 0.15, f"{y:.1f}", ha="center", fontsize=8)
    return _save(fig, out_dir, "height_by_magnitude_band.svg")


def deaths_concentration_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    deaths = df["total_deaths"].dropna().sort_values(ascending=False)
    cumulative = deaths.cumsum() / deaths.sum() * 100
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(range(1, len(cumulative) + 1), cumulative.values, color=ACCENT2)
    ax.set_xscale("log")
    ax.set_title("Recorded deaths are concentrated in a few mega-events")
    ax.set_xlabel("Deadliest events, ranked (log scale)")
    ax.set_ylabel("Cumulative share of recorded deaths (%)")
    ax.axhline(50, color="grey", linestyle="--", linewidth=1)
    return _save(fig, out_dir, "deaths_concentration.svg")


def world_map_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    sub = df.dropna(subset=["latitude", "longitude"])
    fig, ax = plt.subplots(figsize=(9, 4.6))
    sizes = 6 + 26 * (sub["earthquake_magnitude"].fillna(6.5) - 5).clip(lower=0)
    scatter = ax.scatter(sub["longitude"], sub["latitude"], s=sizes,
                         c=sub["earthquake_magnitude"], cmap="YlOrRd",
                         alpha=0.65, edgecolors="none")
    ax.set_title("Where confirmed tsunamis happened, 1900-2023")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_xlim(-180, 180)
    ax.set_ylim(-65, 75)
    fig.colorbar(scatter, ax=ax, label="Earthquake magnitude", shrink=0.85)
    return _save(fig, out_dir, "event_map.svg")
