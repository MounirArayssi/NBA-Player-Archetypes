"""Hustle stats (LeagueHustleStatsPlayer, season Totals). Usable from 2016-17.

2015-16 exists on NBA.com but covers ~2 games per player, so endpoints.yaml
sets first_season = 2016-17 and earlier seasons are recorded as not_available.
"""
import pandas as pd

from src.collect.nba_common import fetch, load, prefixed

DATASET = "hustle"
KEEP = ["G", "MIN", "CONTESTED_SHOTS", "CONTESTED_SHOTS_2PT", "CONTESTED_SHOTS_3PT",
        "DEFLECTIONS", "CHARGES_DRAWN", "SCREEN_ASSISTS", "SCREEN_AST_PTS",
        "OFF_LOOSE_BALLS_RECOVERED", "DEF_LOOSE_BALLS_RECOVERED", "LOOSE_BALLS_RECOVERED",
        "OFF_BOXOUTS", "DEF_BOXOUTS", "BOX_OUTS"]


def fetch_season(season: str) -> dict:
    return {DATASET: fetch(DATASET, season)}


def load_season(season: str) -> pd.DataFrame | None:
    df = load(DATASET, season)
    if df is None:
        return None
    keep = [c for c in KEEP if c in df.columns]
    return prefixed(df, "hus_", keep=keep)
