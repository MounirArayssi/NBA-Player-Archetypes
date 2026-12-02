"""Team-side data needed for joins and the qualified threshold.

player_game_logs -> player_team_stints (player x team x season: games, minutes),
                    so later team / champion analysis knows who played where.
team_totals      -> team games played per season (league-average games for the
                    2019-20 / 2020-21 minutes threshold) and team totals.
"""
import pandas as pd

from src.collect.nba_common import drop_rank_cols, fetch, load

DATASETS = ["player_game_logs", "team_totals"]


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def load_stints(season: str) -> pd.DataFrame | None:
    gl = load("player_game_logs", season)
    if gl is None:
        return None
    gl = gl.copy()
    gl["GAME_DATE"] = pd.to_datetime(gl["GAME_DATE"])
    st = (gl.groupby(["PLAYER_ID", "PLAYER_NAME", "TEAM_ID", "TEAM_ABBREVIATION"], as_index=False)
            .agg(GP=("GAME_ID", "nunique"), MIN=("MIN", "sum"),
                 FIRST_GAME=("GAME_DATE", "min"), LAST_GAME=("GAME_DATE", "max")))
    st["SEASON"] = season
    return st.sort_values(["PLAYER_ID", "FIRST_GAME"]).reset_index(drop=True)


def load_team_totals(season: str) -> pd.DataFrame | None:
    df = load("team_totals", season)
    if df is None:
        return None
    df = drop_rank_cols(df).copy()
    df["SEASON"] = season
    return df
