"""Synergy play types (SynergyPlayTypes, offensive, player level, season Totals).

One API call per play type per season. Two quirks handled here:
  1. Traded players appear once PER TEAM -> rows are summed / possession-weighted.
  2. Players below Synergy's possession floor are simply not listed. Per the
     agreed decision they become 0 possessions with syn_<type>_listed = False.
     PPP / efficiency stay NaN for unlisted players (no possessions to measure).
     Exception: 2023-24 Spotup / Cut / Transition, where NBA.com's player list is
     incomplete -> unlisted stays NaN with syn_<type>_listed = <NA> (unknown).
No pick-and-pop type exists; pops live inside PRRollman.
"""
import pandas as pd

from src.collect.nba_common import fetch, load
from src.config import endpoints

DATASET = "synergy"
CODES = {
    "Isolation": "iso", "PRBallHandler": "prbh", "PRRollman": "prrm", "Spotup": "spot",
    "OffScreen": "offscr", "Handoff": "hoff", "Postup": "post", "Cut": "cut",
    "Transition": "trans",
}
SUM_COLS = ["POSS", "PTS", "FGM", "FGA", "FGMX"]
RATE_COLS = ["FG_PCT", "EFG_PCT", "FT_POSS_PCT", "TOV_POSS_PCT", "SF_POSS_PCT",
             "PLUSONE_POSS_PCT", "SCORE_POSS_PCT"]


def play_types() -> list[str]:
    return endpoints()[DATASET]["play_types"]


def fetch_season(season: str) -> dict:
    return {f"{DATASET}:{pt}": fetch(DATASET, season, variant=pt,
                                     extra_params={"play_type_nullable": pt})
            for pt in play_types()}


def _combine_teams(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse one-row-per-team into one row per player."""
    df = df.copy()
    # Player's total possessions with that team = POSS / POSS_PCT (needed to re-derive POSS_PCT).
    df["TEAM_TOTAL_POSS"] = df["POSS"] / df["POSS_PCT"].where(df["POSS_PCT"] > 0)
    for c in RATE_COLS:
        df[c] = df[c] * df["POSS"]  # weight rates by possessions before summing
    g = df.groupby("PLAYER_ID", as_index=False)[SUM_COLS + RATE_COLS + ["TEAM_TOTAL_POSS", "GP"]].sum()
    for c in RATE_COLS:
        g[c] = g[c] / g["POSS"].where(g["POSS"] > 0)
    g["PPP"] = g["PTS"] / g["POSS"].where(g["POSS"] > 0)
    g["POSS_PCT"] = g["POSS"] / g["TEAM_TOTAL_POSS"]
    return g.drop(columns="TEAM_TOTAL_POSS")


def load_season(season: str) -> pd.DataFrame | None:
    """Wide table: syn_<code>_POSS, _PPP, _POSS_PCT, ... + syn_<code>_listed."""
    out = None
    for pt in play_types():
        df = load(DATASET, season, variant=pt)
        if df is None:
            continue
        g = _combine_teams(df)[["PLAYER_ID", "GP", "POSS", "POSS_PCT", "PPP", "PTS"] + RATE_COLS]
        code = CODES[pt]
        g = g.rename(columns=lambda c: c if c == "PLAYER_ID" else f"syn_{code}_{c}")
        g[f"syn_{code}_listed"] = True
        out = g if out is None else out.merge(g, on="PLAYER_ID", how="outer")
    return out


def fill_unlisted(player_table: pd.DataFrame) -> pd.DataFrame:
    """After merging onto the full player list: unlisted -> 0 poss, listed=False.

    Only applied for seasons where Synergy data exists at all. Exception: the
    (season, play type) pairs in endpoints.yaml synergy.incomplete_player_data,
    where NBA.com's player list is known to be incomplete. There an unlisted
    player is genuinely unknown, so values stay NaN and syn_<code>_listed = <NA>.
    """
    incomplete = endpoints()[DATASET].get("incomplete_player_data", {}) or {}
    for pt, code in CODES.items():
        flag = f"syn_{code}_listed"
        if flag not in player_table:
            continue
        bad_seasons = [s for s, types in incomplete.items() if pt in types]
        has_season = player_table.groupby("SEASON")[flag].transform(lambda s: s.notna().any())
        unlisted = has_season & player_table[flag].isna()
        trusted = unlisted & ~player_table["SEASON"].isin(bad_seasons)

        # Nullable boolean: True = listed, False = below Synergy floor (0 poss), <NA> = unknown.
        listed = player_table[flag].astype("boolean")
        listed[trusted] = False
        player_table[flag] = listed
        for c in ("POSS", "POSS_PCT", "PTS", "GP"):
            player_table.loc[trusted, f"syn_{code}_{c}"] = 0
    return player_table
