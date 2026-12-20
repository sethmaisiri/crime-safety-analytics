from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "outputs"

# City of Somerville, MA open-data portal (Socrata): "Police Data: Crime Reports" (2017 - present)
SOCRATA_DOMAIN = "data.somervillema.gov"
SOCRATA_DATASET_ID = "aghs-hqvg"
SOCRATA_LIMIT = 50000

RAW_FILE = "somerville_crime_reports.csv"
