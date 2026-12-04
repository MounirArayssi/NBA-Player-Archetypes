"""Tracking defense.

pt_defense_rim    -> rim_*  NBA.com 'rim protection': DEF_RIM_FGM / FGA / FG_PCT (primary rim metric).
pt_defend_lt6ft   -> lt6_*  opponent shots within 6 ft incl. NS_LT_06_PCT (opponents' normal
                            FG% on those shots) -> rim FG% vs expected.
pt_defend_overall -> dov_*  all shots defended: D_FG_PCT vs NORMAL_FG_PCT (PCT_PLUSMINUS < 0 = good)
                            -> tracking half of defensive impact for perimeter players.
"""
import pandas as pd

from src.collect.nba_common import fetch, load

DATASETS = ["pt_defense_rim", "pt_defend_lt6ft", "pt_defend_overall"]


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def _combine_split_rows(df: pd.DataFrame, fgm: str, fga: str, pct: str, rates: list[str]) -> pd.DataFrame:
    """NBA.com occasionally splits one player into two rows with different
    PLAYER_POSITION labels (e.g. Jordan Hamilton 2013-14: 'F' 37 GP + 'F-G' 20 GP).
    Sum the counts and re-weight the rates by attempts so each player has one row.
    """
    if not df["PLAYER_ID"].duplicated().any():
        return df
    df = df.copy()
    for c in rates:
        df[c] = df[c] * df[fga]
    g = df.groupby("PLAYER_ID", as_index=False)[["GP", fgm, fga] + rates].sum()
    att = g[fga].where(g[fga] > 0)
    for c in rates:
        g[c] = g[c] / att
    g[pct] = g[fgm] / att
    return g


def _defend(dataset: str, season: str, prefix: str, fgm: str, fga: str, pct: str,
            rates: list[str]) -> pd.DataFrame | None:
    df = load(dataset, season)
    if df is None:
        return None
    df = _combine_split_rows(df.rename(columns={"CLOSE_DEF_PERSON_ID": "PLAYER_ID"}), fgm, fga, pct, rates)
    df = df[["PLAYER_ID", fgm, fga, pct] + rates]
    return df.rename(columns=lambda c: c if c == "PLAYER_ID" else f"{prefix}{c}")


def load_season(season: str) -> pd.DataFrame | None:
    parts = []
    rim = load("pt_defense_rim", season)
    if rim is not None:
        parts.append(rim[["PLAYER_ID", "DEF_RIM_FGM", "DEF_RIM_FGA", "DEF_RIM_FG_PCT"]].rename(
            columns=lambda c: c if c == "PLAYER_ID" else f"rim_{c}"))
    lt6 = _defend("pt_defend_lt6ft", season, "lt6_", "FGM_LT_06", "FGA_LT_06", "LT_06_PCT",
                  ["FREQ", "NS_LT_06_PCT", "PLUSMINUS"])
    dov = _defend("pt_defend_overall", season, "dov_", "D_FGM", "D_FGA", "D_FG_PCT",
                  ["FREQ", "NORMAL_FG_PCT", "PCT_PLUSMINUS"])
    parts += [p for p in (lt6, dov) if p is not None]
    if not parts:
        return None
    out = parts[0]
    for p in parts[1:]:
        out = out.merge(p, on="PLAYER_ID", how="outer")
    return out
