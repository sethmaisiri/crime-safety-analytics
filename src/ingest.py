"""Load raw crime reports from the Socrata API or a CSV in data/raw/."""
from __future__ import annotations
import logging
from io import StringIO
import pandas as pd
import requests
from src import config

log = logging.getLogger(__name__)


def from_socrata() -> pd.DataFrame:
    url = f"https://{config.SOCRATA_DOMAIN}/resource/{config.SOCRATA_DATASET_ID}.csv"
    frames, offset = [], 0
    while True:
        r = requests.get(url, params={"$limit": config.SOCRATA_LIMIT, "$offset": offset, "$order": ":id"}, timeout=60)
        r.raise_for_status()
        chunk = pd.read_csv(StringIO(r.text))
        if chunk.empty:
            break
        frames.append(chunk)
        offset += config.SOCRATA_LIMIT
        if len(chunk) < config.SOCRATA_LIMIT:
            break
    df = pd.concat(frames, ignore_index=True)
    config.RAW.mkdir(parents=True, exist_ok=True)
    df.to_csv(config.RAW / config.RAW_FILE, index=False)
    return df


def from_csv() -> tuple[pd.DataFrame, str]:
    path = config.RAW / config.RAW_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Download the CSV from https://data.somervillema.gov/d/{config.SOCRATA_DATASET_ID} "
            f"(Export -> CSV), save it as data/raw/{config.RAW_FILE}, or run with --fetch.")
    return pd.read_csv(path), path.name


def load(fetch: bool = False) -> tuple[pd.DataFrame, str]:
    if fetch:
        try:
            return from_socrata(), "Somerville open data (Socrata API)"
        except Exception as exc:
            log.warning("API fetch failed (%s); falling back to data/raw/%s", exc, config.RAW_FILE)
    return from_csv()
