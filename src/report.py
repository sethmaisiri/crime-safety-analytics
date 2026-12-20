"""Outputs: Excel workbook, Tableau-ready CSVs, PNG charts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from src import aggregate as ag

SRC = "Source: City of Somerville, MA - Police Data: Crime Reports"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def write_excel(df, clean_log, path):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        pd.Series(clean_log, name="value").rename_axis("cleaning_step").reset_index().to_excel(xw, sheet_name="Cleaning log", index=False)
        ag.yearly(df).to_excel(xw, sheet_name="By year", index=False)
        ag.by_category(df).to_excel(xw, sheet_name="By category", index=False)
        ag.by_offense_type(df).to_excel(xw, sheet_name="By offense type", index=False)
        ag.by_offense(df).to_excel(xw, sheet_name="By offense", index=False)
        ag.category_by_year(df).to_excel(xw, sheet_name="Category x year")
        ag.offense_type_by_year(df).to_excel(xw, sheet_name="Offense type x year")
        ag.by_ward(df).to_excel(xw, sheet_name="By ward", index=False)
        ag.ward_by_category(df).to_excel(xw, sheet_name="Ward x category")
        ag.by_shift(df).to_excel(xw, sheet_name="By shift", index=False)
        ag.by_weekday(df).to_excel(xw, sheet_name="By weekday", index=False)
        ag.seasonality(df).to_excel(xw, sheet_name="Seasonality", index=False)
        for ws in xw.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = max(12, min(45, max(len(str(c.value or "")) for c in col) + 2))
            ws.freeze_panes = "A2"


def write_tableau_csvs(df, folder):
    folder.mkdir(parents=True, exist_ok=True)
    out = df.copy()
    out["occurred_date"] = out["occurred_date"].dt.strftime("%Y-%m-%d")
    out.to_csv(folder / "incidents_clean.csv", index=False)
    ag.monthly(df).to_csv(folder / "monthly_counts.csv", index=False)
    ag.by_offense_type(df).to_csv(folder / "offense_type_summary.csv", index=False)
    ag.by_ward(df).to_csv(folder / "ward_summary.csv", index=False)


def _save(fig, folder, name):
    fig.text(0.01, 0.01, SRC, fontsize=7, color="gray")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(folder / name, dpi=150)
    plt.close(fig)


def charts(df, folder):
    folder.mkdir(parents=True, exist_ok=True)
    last = ag.latest_date(df)

    y = ag.yearly(df)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = ["#9db4c0" if p else "#2a6f97" for p in y["partial_year"]]
    ax.bar(y["year"].astype(str), y["incidents"], color=colors)
    for x, v in zip(y["year"].astype(str), y["incidents"]):
        ax.text(x, v + 20, f"{v:,}", ha="center", fontsize=8)
    ax.set(title=f"Reported incidents per year (light bar = partial year, data to {last:%d %b %Y})", ylabel="Incidents")
    _save(fig, folder, "incidents_per_year.png")

    m = ag.monthly(df)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(m["month_start"], m["incidents"], color="#2a6f97")
    ax.set(title="Reported incidents per month (incidents with a known date)", ylabel="Incidents")
    _save(fig, folder, "monthly_trend.png")

    o = ag.by_offense_type(df).head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5)); ax.barh(o["offense_type"], o["incidents"], color="#2a6f97")
    ax.set(title="Top 10 offense types (all years)", xlabel="Incidents")
    _save(fig, folder, "top_offense_types.png")

    c = ag.category_by_year(df).T
    fig, ax = plt.subplots(figsize=(9, 4.5)); c.plot(kind="bar", stacked=True, ax=ax, width=0.8)
    ax.set(title="Incidents by category and year", xlabel="", ylabel="Incidents"); ax.legend(fontsize=8)
    plt.setp(ax.get_xticklabels(), rotation=0)
    _save(fig, folder, "category_by_year.png")

    w = ag.by_ward(df)
    fig, ax = plt.subplots(figsize=(8, 4.5)); ax.bar(w["ward"], w["incidents"], color="#2a6f97")
    ax.set(title="Incidents by ward (incidents with a ward recorded)", xlabel="Ward", ylabel="Incidents")
    _save(fig, folder, "incidents_by_ward.png")

    s = ag.seasonality(df)
    fig, ax = plt.subplots(figsize=(9, 4)); ax.bar([MONTHS[int(i) - 1] for i in s["month"]], s["avg_incidents"], color="#2a6f97")
    ax.set(title=f"Average incidents per calendar month, {df['year'].min()}-{last.year - 1} (complete years)", ylabel="Avg incidents")
    _save(fig, folder, "seasonality.png")

    wd = ag.by_weekday(df)
    fig, ax = plt.subplots(figsize=(8, 4)); ax.bar(wd["day_of_week"].str[:3], wd["incidents"], color="#2a6f97")
    ax.set(title="Incidents by day of week (known dates)", ylabel="Incidents")
    _save(fig, folder, "by_weekday.png")
