"""python -m src.run_pipeline [--fetch]

Reads data/raw/somerville_crime_reports.csv (or downloads it with --fetch) and writes:
  outputs/crime_summary.xlsx, outputs/*.png, data/processed/*.csv
"""
import argparse, json, logging
from src import config
from src.clean import clean
from src.ingest import load
from src.report import charts, write_excel, write_tableau_csvs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="download from the Somerville open-data portal")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    raw, label = load(a.fetch)
    df, log = clean(raw)
    print(f"source: {label}\n" + json.dumps(log, indent=2))
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    config.OUT.mkdir(exist_ok=True)
    write_excel(df, log, config.OUT / "crime_summary.xlsx")
    write_tableau_csvs(df, config.PROCESSED)
    charts(df, config.OUT)
    print("Wrote outputs/crime_summary.xlsx, outputs/*.png and data/processed/*.csv")


if __name__ == "__main__":
    main()
