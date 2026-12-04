"""General player dashboards (LeagueDashPlayerStats).

base_totals is the 'spine' of the player-season table: one row per player per
season (traded players already combined by NBA.com, tagged with last team).
Everything else is joined onto it by PLAYER_ID.
"""
import pandas as pd

from src.collect.nba_common import drop_rank_cols, fetch, load, prefixed

# dataset name -> column prefix used in the merged table
DATASETS = {
    "base_totals": "",        # spine: unprefixed totals (GP, MIN, PTS, FGA, ...)
    "starters_totals": "start_",  # games started only -> start_GP = games started
    "base_per100": "p100_",   # per 100 possessions
    "advanced": "adv_",       # USG%, AST%, TS%, REB%, PACE, POSS ...
    "usage": "usg_",          # share-of-team stats (PCT_BLK, PCT_STL, ...)
    "scoring": "scr_",        # assisted / unassisted FGM, 2PM, 3PM splits
    "misc": "misc_",          # paint points, fast break, BLKA, PFD ...
}


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def load_season(season: str) -> pd.DataFrame | None:
    """Base totals + every other dashboard, joined on PLAYER_ID."""
    base = load("base_totals", season)
    if base is None:
        return None
    out = drop_rank_cols(base)
    for ds, prefix in DATASETS.items():
        if ds == "base_totals":
            continue
        df = load(ds, season)
        if df is not None:
            out = out.merge(prefixed(df, prefix), on="PLAYER_ID", how="left")
    return out
