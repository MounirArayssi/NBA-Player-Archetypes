"""Tracking defense: rim protection.

Primary   (pt_defense_rim): NBA.com 'rim protection' - DEF_RIM_FGM / FGA / FG_PCT.
Secondary (pt_defend_lt6ft): opponent shots within 6 ft incl. NS_LT_06_PCT
           (opponents' normal FG% on those shots) -> lets us compute 'vs expected'.
"""
import pandas as pd

from src.collect.nba_common import fetch, load

DATASETS = ["pt_defense_rim", "pt_defend_lt6ft"]


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def _combine_split_rows(lt6: pd.DataFrame) -> pd.DataFrame:
    """NBA.com occasionally splits one player into two rows with different
    PLAYER_POSITION labels (e.g. Jordan Hamilton 2013-14: 'F' 37 GP + 'F-G' 20 GP).
    Sum the counts and re-weight the rates by attempts so each player has one row.
    """
    if not lt6["PLAYER_ID"].duplicated().any():
        return lt6
    lt6 = lt6.copy()
    for c in ("FREQ", "NS_LT_06_PCT", "PLUSMINUS"):
        lt6[c] = lt6[c] * lt6["FGA_LT_06"]
    g = lt6.groupby("PLAYER_ID", as_index=False)[
        ["GP", "FGM_LT_06", "FGA_LT_06", "FREQ", "NS_LT_06_PCT", "PLUSMINUS"]].sum()
    fga = g["FGA_LT_06"].where(g["FGA_LT_06"] > 0)
    for c in ("FREQ", "NS_LT_06_PCT", "PLUSMINUS"):
        g[c] = g[c] / fga
    g["LT_06_PCT"] = g["FGM_LT_06"] / fga
    return g


def load_season(season: str) -> pd.DataFrame | None:
    rim = load("pt_defense_rim", season)
    lt6 = load("pt_defend_lt6ft", season)
    out = None
    if rim is not None:
        out = rim[["PLAYER_ID", "DEF_RIM_FGM", "DEF_RIM_FGA", "DEF_RIM_FG_PCT"]].rename(
            columns=lambda c: c if c == "PLAYER_ID" else f"rim_{c}")
    if lt6 is not None:
        lt6 = lt6.rename(columns={"CLOSE_DEF_PERSON_ID": "PLAYER_ID"})
        lt6 = _combine_split_rows(lt6)
        lt6 = lt6[["PLAYER_ID", "FREQ", "FGM_LT_06", "FGA_LT_06", "LT_06_PCT", "NS_LT_06_PCT", "PLUSMINUS"]]
        lt6 = lt6.rename(columns=lambda c: c if c == "PLAYER_ID" else f"lt6_{c}")
        out = lt6 if out is None else out.merge(lt6, on="PLAYER_ID", how="outer")
    return out
