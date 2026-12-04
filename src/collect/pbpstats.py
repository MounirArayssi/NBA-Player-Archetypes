"""pbpstats.com player totals (https://api.pbpstats.com/get-totals/nba), regular season.

Third-party site with no published terms: we make one request per season, cache it
in data/raw/pbpstats/<season>.json, wait >= 5 s between calls, and credit
"via pbpstats.com" wherever the numbers are published.

Rows are keyed by NBA.com player ID (EntityId) with traded players already
combined, so no name matching is needed. Missing keys mean 0.

Zones (pbpstats library source): AtRim < 4 ft (~ NBA restricted area),
ShortMidRange 4-14 ft, LongMidRange >= 14 ft, Corner3 / Arc3 by court y-coordinate.

Used for:
  * unassisted FGM% outside the rim  (Scoring Creator gate)
  * charge fouls drawn, loose-ball fouls drawn  (Connector hustle category, every season)
"""
import json
import time

import pandas as pd
import requests

from src import cache
from src.config import external_apis, path, settings

KEY = "pbpstats_totals"
HEADERS = {"User-Agent": "Mozilla/5.0 (personal NBA analytics project; cached, ~13 requests total)"}

# Counting columns kept (missing -> 0) and the rate columns kept as-is.
COUNTS = ["GamesPlayed", "Minutes", "OffPoss", "DefPoss", "FG2M", "FG2A", "FG3M", "FG3A",
          "AtRimFGM", "AtRimFGA", "ShortMidRangeFGM", "ShortMidRangeFGA",
          "LongMidRangeFGM", "LongMidRangeFGA", "Corner3FGM", "Corner3FGA", "Arc3FGM", "Arc3FGA",
          "PtsAssisted2s", "PtsUnassisted2s", "PtsAssisted3s", "PtsUnassisted3s", "PtsPutbacks",
          "Charge Fouls Drawn", "Loose Ball Fouls Drawn", "Offensive Fouls Drawn"]
RATES = ["AtRimPctAssisted", "ShortMidRangePctAssisted", "LongMidRangePctAssisted",
         "Corner3PctAssisted", "Arc3PctAssisted"]
_last_call = 0.0


def raw_file(season: str):
    return path("raw_pbpstats") / f"{season}.json"


def fetch_season(season: str) -> dict:
    """Download + cache one season (skips if cached). Returns {key: status}."""
    global _last_call
    f = raw_file(season)
    if f.exists():
        return {KEY: "cached"}
    spec = external_apis()[KEY]
    cfg = settings()["requests"]["pbpstats"]
    params = {**spec["params"], "Season": season}
    err = ""
    for attempt in range(cfg["max_retries"]):
        wait = _last_call + cfg["min_delay_seconds"] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            r = requests.get(spec["url"], params=params, headers=HEADERS, timeout=cfg["timeout_seconds"])
            r.raise_for_status()
            raw = r.json()
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(raw), encoding="utf-8")
            n = len(raw.get("multi_row_table_data", []))
            cache.record(KEY, season, "", "ok" if n else "empty", rows=n)
            return {KEY: "ok" if n else "empty"}
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
            time.sleep(cfg["min_delay_seconds"] * (2 ** (attempt + 1)))
    cache.record(KEY, season, "", "error", error=err)
    return {KEY: "error"}


def load_season(season: str) -> pd.DataFrame | None:
    """Tidy table: PLAYER_ID + pbp_<col> (spaces removed from column names)."""
    f = raw_file(season)
    if not f.exists():
        return None
    rows = json.loads(f.read_text(encoding="utf-8"))["multi_row_table_data"]
    df = pd.DataFrame(rows)
    out = pd.DataFrame({"PLAYER_ID": df["EntityId"].astype("int64")})
    for c in COUNTS:
        out[c] = pd.to_numeric(df[c], errors="coerce").fillna(0) if c in df else 0.0
    for c in RATES:
        out[c] = pd.to_numeric(df[c], errors="coerce") if c in df else float("nan")
    if out["PLAYER_ID"].duplicated().any():
        raise ValueError(f"pbpstats {season}: duplicate player IDs")
    return out.rename(columns=lambda c: c if c == "PLAYER_ID" else "pbp_" + c.replace(" ", ""))
