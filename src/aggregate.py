"""Aggregations that feed the Excel workbook, charts and findings."""
import pandas as pd

DOW = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SHIFT_ORDER = ["Day (8AM-4PM)", "Evening (4PM-Midnight)", "Night (Midnight-8AM)"]


def latest_date(df):
    return df["occurred_date"].max()


def yearly(df):
    """Incidents per year; flags the final year as partial and adds a same-period comparison."""
    out = df.groupby("year").size().rename("incidents").reset_index()
    last = latest_date(df)
    out["partial_year"] = out["year"] == last.year
    out["yoy_pct"] = (out["incidents"].pct_change() * 100).round(1)
    # fair comparison for the partial year: incidents up to the same month/day in every year (dated rows only)
    cutoff = (last.month, last.day)
    d = df[df["date_known"]]
    same = d[(d["month"] < cutoff[0]) | ((d["month"] == cutoff[0]) & (d["occurred_date"].dt.day <= cutoff[1]))]
    out = out.merge(same.groupby("year").size().rename("incidents_jan1_to_latest_date").reset_index(), on="year", how="left")
    return out


def monthly(df):
    d = df[df["date_known"]]
    m = d.groupby(d["occurred_date"].dt.to_period("M").dt.to_timestamp()).size()
    return m.rename("incidents").rename_axis("month_start").reset_index()


def by_category(df):
    t = df["category"].value_counts().rename_axis("category").reset_index(name="incidents")
    t["share_pct"] = (t["incidents"] / t["incidents"].sum() * 100).round(1)
    return t


def by_offense_type(df):
    t = df["offense_type"].value_counts().rename_axis("offense_type").reset_index(name="incidents")
    t["share_pct"] = (t["incidents"] / t["incidents"].sum() * 100).round(1)
    return t


def by_offense(df):
    t = df.groupby(["offense_type", "offense"]).size().rename("incidents").reset_index()
    return t.sort_values("incidents", ascending=False)


def category_by_year(df):
    return df.pivot_table(index="category", columns="year", values="incident_id", aggfunc="count", fill_value=0)


def offense_type_by_year(df):
    return df.pivot_table(index="offense_type", columns="year", values="incident_id", aggfunc="count", fill_value=0)


def by_ward(df):
    w = df.dropna(subset=["ward"])
    t = w.groupby("ward").size().rename("incidents").reset_index()
    t["share_pct"] = (t["incidents"] / t["incidents"].sum() * 100).round(1)
    return t.sort_values("incidents", ascending=False)


def ward_by_category(df):
    return df.dropna(subset=["ward"]).pivot_table(index="ward", columns="category", values="incident_id", aggfunc="count", fill_value=0)


def by_shift(df):
    s = df.dropna(subset=["shift"])
    t = s.groupby("shift").size().rename("incidents").reset_index()
    t["share_pct"] = (t["incidents"] / t["incidents"].sum() * 100).round(1)
    return t.set_index("shift").reindex(SHIFT_ORDER).reset_index()


def by_weekday(df):
    d = df[df["date_known"]]
    t = d.groupby("day_of_week").size().reindex(DOW).rename("incidents").reset_index()
    t["share_pct"] = (t["incidents"] / t["incidents"].sum() * 100).round(1)
    return t


def seasonality(df):
    """Average incidents per calendar month over complete years only (excludes the partial latest year)."""
    d = df[df["date_known"] & (df["year"] < latest_date(df).year)]
    c = d.groupby(["year", "month"]).size().rename("n").reset_index()
    return c.groupby("month")["n"].mean().round(1).rename("avg_incidents").reset_index()
