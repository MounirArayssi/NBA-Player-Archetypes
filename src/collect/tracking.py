"""Second Spectrum player tracking (LeagueDashPtStats, season Totals).

Tracking endpoints only offer Totals / PerGame, so per-100 versions are computed
later in the merge from advanced POSS.
"""
import pandas as pd

from src.collect.nba_common import fetch, load, prefixed

DATASETS = {
    "pt_possessions": "pt_poss_",   # touches, time of possession, sec/dribbles per touch
    "pt_passing": "pt_pass_",       # passes made, potential AST, AST points created
    "pt_drives": "pt_drv_",
    "pt_catch_shoot": "pt_cs_",
    "pt_pull_up": "pt_pu_",
    "pt_rebounding": "pt_reb_",     # contested rebounds (REB_CONTEST_PCT -> Connector hustle)
}


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def load_season(season: str) -> pd.DataFrame | None:
    out = None
    for ds, prefix in DATASETS.items():
        df = load(ds, season)
        if df is None:
            continue
        df = prefixed(df, prefix)
        out = df if out is None else out.merge(df, on="PLAYER_ID", how="outer")
    return out
