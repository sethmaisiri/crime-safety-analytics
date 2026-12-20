# Crime & Safety Data Analytics: Somerville, MA

An analysis of police-reported incidents in Somerville, Massachusetts from **January 2017 to November 2026** (23,912 incidents), built to turn raw records into clean data, SQL insight and dashboard-ready outputs that support public-safety awareness and informed decision-making.

**Stack:** Python (pandas, matplotlib) · Excel (openpyxl) · MySQL 8 · Tableau

**Data:** [City of Somerville, *Police Data: Crime Reports*](https://data.somervillema.gov/d/aghs-hqvg) (open data, refreshed daily with about a month's delay). Each row is one incident and lists only its most severe offense.

![Incidents per year](outputs/incidents_per_year.png)

## Key findings

All numbers come from `outputs/crime_summary.xlsx` and are reproducible with the code in this repo. Counts are reported incidents, not crime rates.

1. **Incidents fell, then rose sharply.** Reported incidents dipped from 2,378 in 2017 to a low of 1,971 in 2021 (−17.1%), then climbed to a peak of **2,990 in 2024** (+51.7% from 2021), before easing to 2,759 in 2025 (−7.7%).
2. **2026 is on a similar level to 2025.** Comparing the same window (1 Jan to 5 Nov, incidents with a known date), 2026 has 2,201 incidents versus 2,100 in 2025 (+4.8%) and 2,286 in 2024 (−3.7%).
3. **Property crime dominates.** 63.4% of incidents are crimes against property, 20.2% "Other", 14.5% crimes against persons and 1.9% crimes against society. Larceny/theft alone is 29.5% of all incidents, followed by assault (12.7%).
4. **Shoplifting drove the recent rise.** Shoplifting incidents went from 94 in 2023 to 366 in 2024 and 433 in 2025. That accounts for most of the 2024 jump in larceny/theft (663 → 929). The data can't say whether this reflects more shoplifting, more reporting, or a change in how incidents are recorded.
5. **One-off spike in card fraud in 2020.** Credit card/ATM fraud rose from 58 incidents in 2019 to 314 in 2020, then fell back to 78 in 2021.
6. **Seasonal pattern.** Averaged over the complete years 2017–2025, October is the busiest month (about 198 incidents) and February the quietest (about 152).
7. **Weekdays are busier than weekends.** Friday has the most dated incidents (3,283) and Sunday the fewest (2,329).
8. **Most incidents are logged on the day shift.** 50.4% on the 8AM–4PM shift, 40.6% on 4PM–midnight and only 9.1% overnight.
9. **Geography is uneven.** Ward 1 accounts for 30.3% of incidents with a ward recorded (6,366), then Ward 2 with 19.5%. Wards 5 and 7 are the lowest at about 7.6% and 7.7%. These are raw counts and wards differ in population and land use, so they are not comparable as risk levels.

More charts: [`category_by_year`](outputs/category_by_year.png) · [`seasonality`](outputs/seasonality.png) · [`by_weekday`](outputs/by_weekday.png) · [`incidents_by_ward`](outputs/incidents_by_ward.png) · [`top_offense_types`](outputs/top_offense_types.png) · [`monthly_trend`](outputs/monthly_trend.png)

## Data quality notes (important when reading the results)

- **2,798 "sensitive" incidents have only a year.** The city removes the day/month, shift and block for these. They are kept in yearly, category and offense counts but excluded from month, weekday and shift analysis. About 68% of them are crimes against persons (assault, sex offenses, family offenses), so time-of-year and shift results under-represent those offenses.
- **2026 is partial and looks different.** The data runs to 5 Nov 2026, and 2026 has no year-only incidents yet. Its "crimes against person" count (170) is therefore understated relative to earlier years. Use the same-period comparison above, not the raw 2026 total.
- **Only the most severe offense per incident is listed**, so counts are of incidents, not of every offense committed.
- **No coordinates or street names** are published, only ward and a census block code. This project therefore has no point map. Use the block code or ward for geographic views.
- "Other Criminal MV Offenses" swings widely (48 in 2021, 585 in 2024). The dataset doesn't explain it, so treat that category cautiously.
- One record with no offense information was dropped. No duplicate incidents were found.

## Pipeline

```
data/raw/somerville_crime_reports.csv   (download from the portal, or use --fetch)
        │
        ▼
  src/ingest.py     load CSV or Socrata API
  src/clean.py      validate schema, drop incomplete rows, build real dates from month/day + year,
                    tidy text, restore block codes, flag year-only incidents; every step is counted
  src/aggregate.py  yearly (with same-period comparison), category, offense type, ward, shift, weekday, seasonality
        │
        ├──► outputs/crime_summary.xlsx    12-sheet workbook (incl. cleaning log)
        ├──► outputs/*.png                 charts
        └──► data/processed/*.csv ──► MySQL (sql/) and Tableau
```

## Quick start

```bash
git clone https://github.com/sethmaisiri/crime-safety-analytics.git
cd crime-safety-analytics
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. get the data: open https://data.somervillema.gov/d/aghs-hqvg -> Export -> CSV
#    and save it as data/raw/somerville_crime_reports.csv   (or try: python -m src.run_pipeline --fetch)
# 2. run
python -m src.run_pipeline
pytest
```

## MySQL

```bash
mysql --local-infile=1 -u <user> -p < sql/schema.sql       # creates the DB and table, loads data/processed/incidents_clean.csv
mysql -u <user> -p < sql/analysis_queries.sql
```

`sql/analysis_queries.sql` has 9 queries: year-over-year change (window functions), a same-period comparison for the partial year, category and offense-type mix, each ward's top offense type (CTE with `ROW_NUMBER`), shift split, seasonality, biggest movers between years, and shoplifting by year. The queries were run and checked against the real data in SQLite, and their results match the Python output.

## Tableau

Connect Tableau to the files in `data/processed/`:

- `incidents_clean.csv`: one row per incident
- `monthly_counts.csv`: monthly time series
- `offense_type_summary.csv`, `ward_summary.csv`

Suggested dashboard: yearly trend with a partial-year marker, category stacked by year, top offense types, ward bars, month × weekday patterns, with filters for year, category and ward.

## Limitations

- Reported incidents are not the same as actual crime. Reporting and recording practices change over time.
- No population or exposure data, so counts are not per-capita rates.
- Findings describe patterns, not causes.

## Project structure

```
src/        ingest, clean, aggregate, report, pipeline
sql/        MySQL schema/load and analysis queries
data/raw/   input CSV (git-ignored)    data/processed/  cleaned outputs
outputs/    Excel workbook and charts
tests/      pytest checks for the cleaning rules
```

## Author

Seth Maisiri · [github.com/sethmaisiri](https://github.com/sethmaisiri)

## License

MIT. See [LICENSE](LICENSE). The data belongs to the City of Somerville and is subject to its open-data terms.
