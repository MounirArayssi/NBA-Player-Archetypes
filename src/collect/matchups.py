"""Defensive matchup data (2017-18+).

matchups_rollup  -> one row per defender: share of matchup time vs G / F / C
                    (merged into the player-season table as mu_pct_G/F/C).
season_matchups  -> every offense x defense pair (~134k rows/season). Too long for
                    the player table; saved separately and used in Phase 2 to
                    compute matchup difficulty.
"""
import pandas as pd

from src.collect.nba_common import fetch, load

DATASETS = ["matchups_rollup", "season_matchups"]


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def load_rollup(season: str) -> pd.DataFrame | None:
    df = load("matchups_rollup", season)
    if df is None or df.empty:
        return None
    pct = df.pivot_table(index="DEF_PLAYER_ID", columns="POSITION", values="PERCENT_OF_TIME", aggfunc="sum")
    # Fixed G / F / C buckets; a bucket the defender never guarded is 0%, not missing.
    # NBA.com also emits a stray 'P' bucket in 2017-18 only (~1% of defenders); it is
    # dropped, so those few defenders' G+F+C shares sum to slightly under 1.
    pct = pct.reindex(columns=["G", "F", "C"]).fillna(0).add_prefix("mu_pct_")
    tot = df[df["POSITION"] == "TOTAL"].set_index("DEF_PLAYER_ID")["PARTIAL_POSS"].rename("mu_partial_poss")
    out = pct.join(tot).reset_index().rename(columns={"DEF_PLAYER_ID": "PLAYER_ID"})
    out.columns.name = None
    return out


def load_pairs(season: str) -> pd.DataFrame | None:
    df = load("season_matchups", season)
    if df is None or df.empty:
        return None
    df = df.copy()
    df["SEASON"] = season
    return df
