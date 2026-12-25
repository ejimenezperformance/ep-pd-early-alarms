"""Download Statcast search results grouped by player, per half-season (regular season only).
Both date bounds are inclusive on Savant."""
from __future__ import annotations

import io
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
URL = "https://baseballsavant.mlb.com/statcast_search/csv"
YEARS = range(2015, 2027)
HALVES = {1: ("03-01", "06-30"), 2: ("07-01", "11-30")}
FILTERS = {"all": {}, "oz": {"hfZ": "11|12|13|14|"}, "fb": {"hfPT": "FF|SI|"}}
QUERIES = {"batter": ("all", "oz"), "pitcher": ("all", "oz", "fb")}


def fetch(role: str, year: int, half: int, flt: str) -> pd.DataFrame:
    a, b = HALVES[half]
    params = {"all": "true", "hfGT": "R|", "hfSea": f"{year}|", "player_type": role,
              "game_date_gt": f"{year}-{a}", "game_date_lt": f"{year}-{b}", "group_by": "name",
              "min_pitches": 0, "min_results": 0, "min_pas": 0, "sort_col": "pitches", "sort_order": "desc",
              "type": "", **FILTERS[flt]}
    for attempt in range(3):
        try:
            r = requests.get(URL, params=params, timeout=180)
            r.raise_for_status()
            text = r.content.decode("utf-8-sig")
            return pd.read_csv(io.StringIO(text)) if text.strip() else pd.DataFrame()
        except (requests.RequestException, pd.errors.ParserError):
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed {role} {year} {half} {flt}")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for y in YEARS:
        for h in HALVES:
            for role, flts in QUERIES.items():
                for f in flts:
                    out = RAW / f"{role}_{y}_h{h}_{f}.csv"
                    if out.exists():
                        continue
                    df = fetch(role, y, h, f)
                    df.to_csv(out, index=False)
                    print(role, y, h, f, len(df), file=sys.stderr)
                    time.sleep(1)


if __name__ == "__main__":
    main()
