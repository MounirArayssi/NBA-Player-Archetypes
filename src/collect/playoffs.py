"""Playoff game logs (LeagueGameLog, SeasonType = Playoffs) for Phase 3 team analysis.

player_playoff_stints -> player x team x season: playoff games + minutes (team-specific).
team_playoff_results  -> one row per playoff team: series played / won, games, wins,
                         furthest round, finalist / champion flags.

Play-in games are a separate NBA.com season type and are not included, so every
team here made the 16-team bracket. Rounds: 1 = first round, 2 = conference
semifinals, 3 = conference finals, 4 = Finals.
"""
import pandas as pd

from src.collect.nba_common import fetch, load

DATASETS = ["playoff_player_game_logs", "playoff_team_game_logs"]
ROUND_NAMES = {1: "First round", 2: "Conf. semifinals", 3: "Conf. finals", 4: "Finals"}


def fetch_season(season: str) -> dict:
    return {ds: fetch(ds, season) for ds in DATASETS}


def load_stints(season: str) -> pd.DataFrame | None:
    gl = load("playoff_player_game_logs", season)
    if gl is None or gl.empty:
        return None
    st = (gl.groupby(["PLAYER_ID", "PLAYER_NAME", "TEAM_ID", "TEAM_ABBREVIATION"], as_index=False)
            .agg(PO_GP=("GAME_ID", "nunique"), PO_MIN=("MIN", "sum")))
    st["SEASON"] = season
    return st


def load_results(season: str) -> pd.DataFrame | None:
    """Series-level results derived from team game logs."""
    tg = load("playoff_team_game_logs", season)
    if tg is None or tg.empty:
        return None
    tg = tg.copy()
    tg["OPP"] = tg["MATCHUP"].str.split().str[-1]          # 'MIA @ SAS' -> 'SAS'
    tg["GAME_DATE"] = pd.to_datetime(tg["GAME_DATE"])
    series = (tg.groupby(["TEAM_ID", "TEAM_ABBREVIATION", "OPP"], as_index=False)
                .agg(G=("GAME_ID", "nunique"), W=("WL", lambda s: (s == "W").sum()),
                     START=("GAME_DATE", "min")))
    series["WON"] = series["W"] >= 4
    # Round number = order of the series within the team's playoff run.
    series["ROUND"] = series.groupby("TEAM_ID")["START"].rank(method="first").astype(int)
    res = (series.groupby(["TEAM_ID", "TEAM_ABBREVIATION"], as_index=False)
                 .agg(PO_SERIES=("OPP", "size"), PO_SERIES_WON=("WON", "sum"),
                      PO_GAMES=("G", "sum"), PO_WINS=("W", "sum")))
    res["PO_ROUND_REACHED"] = res["PO_SERIES"]
    res["PO_ROUND_NAME"] = res["PO_ROUND_REACHED"].map(ROUND_NAMES)
    res["FINALIST"] = res["PO_ROUND_REACHED"] == 4
    res["CHAMPION"] = res["PO_SERIES_WON"] == 4
    res["SEASON"] = season
    n_champs = int(res["CHAMPION"].sum())
    if n_champs != 1 or len(res) != 16:
        raise ValueError(f"{season}: expected 16 playoff teams and 1 champion, got {len(res)} / {n_champs}")
    return res
