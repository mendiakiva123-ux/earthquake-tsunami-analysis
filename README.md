# Earthquake & Tsunami Analysis, 1900–2023

An end-to-end data analysis of 938 confirmed tsunami events from the
NOAA/NCEI tsunami event database, built to answer a practical question:
**how well does earthquake magnitude predict how destructive a tsunami
will be — and where does that prediction break down?**

![Where confirmed tsunamis happened](outputs/event_map.svg)

## What I did in this project

This repository is my own work, from raw data to published findings:

- **Collected and cleaned the data** — took the raw NOAA/NCEI export
  (1,443 events, 46 columns, with a literal `Nan` string wherever a space
  belongs), normalised column names and text values, coerced numeric
  fields, and mapped the NCEI validity and cause codes to readable labels
  (`src/data.py`).
- **Defined a defensible analysis set** — kept only probable or definite
  tsunamis (NCEI validity code ≥ 3), leaving 938 events across 77
  countries, instead of analysing doubtful historical entries as fact.
- **Ran the analysis** (`src/analysis.py`) — trends per decade, geography,
  cause breakdown, and rank (Spearman) correlations between earthquake
  magnitude and wave height, deaths, damage and houses destroyed, chosen
  because the outcome variables are extremely right-skewed.
- **Built the visualisations** (`src/visualization.py`) — six charts,
  including a global event map and a deaths-concentration curve.
- **Wrote tests** (`tests/`) covering the cleaning rules and the analysis
  functions, and a single pipeline command that reproduces every table
  and chart in `outputs/` from the raw CSV.

## Key findings

All numbers below are computed by the pipeline and stored in
`outputs/headline_numbers.json`.

1. **Most tsunamis are earthquake-driven, but not all.** 79.0% of confirmed
   events were caused by an earthquake alone; adding earthquake-plus-
   landslide brings it to about 85%. The rest came from volcanoes,
   landslides, meteorological events and explosions.
2. **Magnitude predicts wave height — moderately.** Spearman ρ = 0.37
   (n = 692, p < 0.001). The median maximum water height rises from
   0.2 m for earthquakes below magnitude 7.0 to 5.0 m at magnitude 8.0+,
   and to 23.0 m at magnitude 8.5+. But the scatter is wide: some
   magnitude-7 events produced waves over 10 m, and some magnitude-8
   events barely reached 1 m. Magnitude alone is not a warning system.
3. **Magnitude barely predicts economic damage.** ρ = −0.02
   (n = 122, p = 0.83) — essentially no relationship in this dataset.
   Damage depends far more on what is built on the coast than on the
   size of the earthquake. The 2011 Japan event (magnitude 9.1) caused
   about $220 billion in recorded damage, more than 20× the 2004
   Sumatra event (also 9.1, about $10 billion).
4. **Deaths are concentrated in a handful of mega-events.** Of
   1,137,598 recorded deaths across the 319 events that report them,
   the five deadliest events account for 73.3%. Note that the source's
   "total deaths" combines earthquake and tsunami deaths, which is why
   Haiti 2010 (316,000) and Peru 1970 (66,794) rank so high despite
   small waves — see Limitations.
5. **Japan dominates the record.** 166 confirmed events, more than
   double the next countries (Indonesia and the USA, 73 each), followed
   by Russia (67) and Papua New Guinea (48) — the Pacific Ring of Fire
   in one table.
6. **Recorded events rise over time; waves do not.** Confirmed events
   per decade grew from 53 in the 1900s to 150 in the 2010s, while the
   median maximum water height fell from 1.45 m to 0.2 m. That pattern
   is consistent with better detection and reporting of small tsunamis,
   not with tsunamis becoming more frequent or weaker.

![Magnitude vs. maximum water height](outputs/magnitude_vs_height.svg)

## Data

- **Source:** NOAA National Centers for Environmental Information (NCEI)
  tsunami event database, exported September 2023. The analysis file is
  included at `data/tsunamis.csv` (162 KB) so the project runs as-is.
- **Coverage:** 1,443 raw events, 1900–2023; 938 confirmed
  (probable/definite) events used for analysis.
- **Key fields:** year, country, location, latitude/longitude,
  earthquake magnitude, maximum water height (m), total deaths, total
  damage (USD millions), houses destroyed, cause and validity codes.

## How to run

Requires Python 3.10+.

```bash
git clone <this-repository>
cd earthquake-tsunami-analysis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.run_pipeline       # regenerates every table and chart
python -m unittest discover -s tests   # or: pytest
```

The pipeline prints the headline numbers and rewrites everything in
`outputs/`: six PNG charts and CSV summary tables
(`events_per_decade.csv`, `top_countries.csv`,
`magnitude_relationships.csv`, `magnitude_bins.csv`,
`cause_breakdown.csv`, `deadliest_events.csv`,
`strongest_earthquakes.csv`, `data_quality.csv`).

An exploratory walkthrough that calls the same modules step by step is in
`notebooks/analysis.ipynb`.

## Project structure

```
earthquake-tsunami-analysis/
├── data/
│   └── tsunamis.csv          # raw NOAA/NCEI export
├── src/
│   ├── data.py               # loading, cleaning, code mapping
│   ├── analysis.py           # trends, geography, correlations, extremes
│   ├── visualization.py      # the six charts
│   └── run_pipeline.py       # one command, raw data -> outputs
├── notebooks/
│   └── analysis.ipynb        # guided walkthrough of the modules
├── outputs/                  # generated charts and summary tables
├── tests/                    # unit tests for cleaning and analysis
├── requirements.txt
└── LICENSE
```

## Limitations

- **"Total deaths" mixes earthquake and tsunami deaths** in the source
  data. Rankings by deaths therefore partly rank earthquakes, not
  tsunamis. I kept the field but flagged it everywhere it is used.
- **Missing data is heavy and non-random.** Among confirmed events,
  total deaths are missing for 66.0%, damage for 86.1% and houses
  destroyed for 84.4%; magnitude is missing for 15.4% and wave height
  for 13.9%. Older and smaller events are the least documented, so
  impact totals are lower bounds.
- **Reporting improves over time**, so the rise in recorded events
  should not be read as a rise in tsunami frequency.
- **Damage figures are nominal** USD millions as recorded, not adjusted
  for inflation or coastal development, which further weakens any
  magnitude–damage comparison across a century.
- A few extreme wave heights (e.g. 524.6 m in Alaska, 1958, a
  landslide-generated splash in Lituya Bay) are real but not comparable
  to open-ocean tsunami waves; medians and rank correlations limit
  their influence.

## Author

Built by [mendiakiva123-ux](https://github.com/mendiakiva123-ux) as a
data-analysis portfolio project, based on a final-project research
proposal on earthquakes and tsunamis in the Pacific Ring of Fire.

## License

Copyright © 2026 mendiakiva123-ux. All rights reserved — see
[LICENSE](LICENSE). The code and analysis in this repository may be
viewed for evaluation purposes; reuse, copying or redistribution
requires the author's written permission. The underlying event data
belongs to NOAA/NCEI and remains subject to its terms.
