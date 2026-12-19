"""Run the full pipeline: clean, analyse, chart, and write summary tables.

Usage:
    python -m src.run_pipeline
"""

from __future__ import annotations

import json
from pathlib import Path

from . import analysis, visualization
from .data import confirmed_events, data_quality_report, load_events

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "tsunamis.csv"
OUTPUTS = ROOT / "outputs"


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    df_all = load_events(DATA_PATH)
    df = confirmed_events(df_all)
    print(f"Loaded {len(df_all)} raw events; {len(df)} confirmed "
          f"(probable/definite), {df['year'].min()}-{df['year'].max()}.")

    decades = analysis.events_per_decade(df)
    countries = analysis.top_countries(df)
    relationships = analysis.magnitude_relationships(df)
    bins = analysis.magnitude_bins(df)
    causes = analysis.cause_breakdown(df)
    deadliest = analysis.extreme_events(df, "total_deaths")
    strongest = analysis.extreme_events(df, "earthquake_magnitude")
    quality = data_quality_report(df)
    headline = analysis.headline_numbers(df_all, df)

    decades.to_csv(OUTPUTS / "events_per_decade.csv", index=False)
    countries.to_csv(OUTPUTS / "top_countries.csv", index=False)
    relationships.to_csv(OUTPUTS / "magnitude_relationships.csv", index=False)
    bins.to_csv(OUTPUTS / "magnitude_bins.csv", index=False)
    causes.to_csv(OUTPUTS / "cause_breakdown.csv", index=False)
    deadliest.to_csv(OUTPUTS / "deadliest_events.csv", index=False)
    strongest.to_csv(OUTPUTS / "strongest_earthquakes.csv", index=False)
    quality.to_csv(OUTPUTS / "data_quality.csv", index=False)
    (OUTPUTS / "headline_numbers.json").write_text(
        json.dumps(headline, indent=2), encoding="utf-8")

    charts = [
        visualization.events_per_decade_chart(decades, OUTPUTS),
        visualization.top_countries_chart(countries, OUTPUTS),
        visualization.magnitude_vs_height_chart(df, OUTPUTS),
        visualization.magnitude_bins_chart(bins, OUTPUTS),
        visualization.deaths_concentration_chart(df, OUTPUTS),
        visualization.world_map_chart(df, OUTPUTS),
    ]
    for chart in charts:
        print(f"Wrote {chart.relative_to(ROOT)}")
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
