"""Shot locations by zone (LeagueDashPlayerShotLocations, DistanceRange='By Zone').

Output columns: zone_<ZONE>_FGM / _FGA / _FG_PCT, e.g. zone_RA_FGA, zone_C3_FGA.
Shares (RA FGA / total FGA, corner-3 share of 3PA) are derived later in the merge.
"""
import pandas as pd

from src.collect.nba_common import fetch, load

DATASET = "shot_locations"

ZONE_CODES = {
    "Restricted Area": "RA",
    "In The Paint (Non-RA)": "PAINT_NONRA",
    "Mid-Range": "MID",
    "Left Corner 3": "LC3",
    "Right Corner 3": "RC3",
    "Above the Break 3": "ATB3",
    "Backcourt": "BACKCOURT",
    "Corner 3": "C3",
}


def fetch_season(season: str) -> dict:
    return {DATASET: fetch(DATASET, season)}


def load_season(season: str) -> pd.DataFrame | None:
    df = load(DATASET, season)
    if df is None:
        return None
    rename = {}
    for col in df.columns:
        if "__" in col:
            zone, stat = col.split("__")
            rename[col] = f"zone_{ZONE_CODES[zone]}_{stat}"
    df = df.rename(columns=rename)
    return df[["PLAYER_ID"] + list(rename.values())]
