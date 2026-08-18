"""
Download daily spot prices from the EIA API and save them as CSVs.

Series used (the three legs of the 3-2-1 crack spread):
  wti  : RWTC                        - WTI crude oil, Cushing OK, $/barrel
  rbob : EER_EPMRR_PF4_Y35NY_DPG     - RBOB regular gasoline, NY Harbor, $/gallon
  ulsd : EER_EPD2DXL0_PF4_Y35NY_DPG  - Ultra-low sulfur diesel, NY Harbor, $/gallon

Run:  python3 download.py
"""

import os

import pandas as pd
import requests

# Key lives here for now (simple > tidy today); moves out before anything goes public.
API_KEY = "wwtn7QagFMYwgTu7pGPueUm6racZHkoTTwb1E0ch"

BASE_URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"
START_DATE = "2010-01-01"


SERIES = {
    "wti": "RWTC",
    "gasoline": "EER_EPMRU_PF4_RGC_DPG",
    "ulsd": "EER_EPD2DXL0_PF4_RGC_DPG",
}



def fetch_series(series_id: str) -> pd.DataFrame:
    """Request one daily series from the EIA v2 API; return a date-indexed DataFrame."""
    params = {
        "api_key": API_KEY,
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": series_id,
        "start": START_DATE,
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "length": 5000,  # max rows per request; ~4,200 expected, so one call suffices
    }
    resp = requests.get(BASE_URL, params=params, timeout=30)
    resp.raise_for_status()  # crash loudly on HTTP errors (bad key = 403)
    rows = resp.json()["response"]["data"]

    if len(rows) == 0:
        raise ValueError(f"No data returned for {series_id} - series ID looks wrong.")
    if len(rows) >= 5000:
        print(f"WARNING: {series_id} hit the 5,000-row cap; data may be truncated.")

    df = pd.DataFrame(rows)[["period", "value"]]
    df["period"] = pd.to_datetime(df["period"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")  # non-numbers -> NaN
    df = df.rename(columns={"period": "date"}).set_index("date").sort_index()
    return df.dropna()  # drop holidays / missing prints


def main() -> None:
    os.makedirs("data", exist_ok=True)
    for name, series_id in SERIES.items():
        df = fetch_series(series_id)
        path = f"data/{name}.csv"
        df.to_csv(path)
        print(
            f"{name:5s} {series_id:28s} {len(df):5d} rows  "
            f"{df.index[0].date()} -> {df.index[-1].date()}"
        )

    # Sanity check: 20 Apr 2020, the day US crude went negative.
    wti = pd.read_csv("data/wti.csv", index_col="date", parse_dates=True)
    print("\nWTI on 2020-04-20 (should be about -37):",
          float(wti.loc["2020-04-20", "value"]))


if __name__ == "__main__":
    main()