"""Placeholder loader for externally sourced defensive metrics (D-RAPM, DARKO, ...).

These are NOT scraped. Download them yourself and save as:

    data/external/defense_metrics.csv

Expected columns (one row per player-season):

    season          required  'YYYY-YY', e.g. '2018-19'
    nba_player_id   optional  NBA.com PLAYER_ID (best; used first when present)
    player_name     required  used to match when nba_player_id is blank
    d_rapm          optional  defensive RAPM (points per 100 possessions, + = good)
    darko_dpm       optional  DARKO defensive DPM (+ = good)
    source          optional  free text, e.g. 'nbarapm.com 2025-12' / 'darko.app'

Any additional numeric columns are carried through with an 'ext_' prefix.
If the file is absent, load_defense_metrics() returns None and the pipeline
simply skips it.
"""
import pandas as pd

from src.collect.bbref_positions import normalize
from src.config import path

FILE = "defense_metrics.csv"
REQUIRED = ["season", "player_name"]


def load_defense_metrics() -> pd.DataFrame | None:
    f = path("external") / FILE
    if not f.exists():
        return None
    df = pd.read_csv(f)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"{f}: missing required columns {missing}")
    return df


def attach(player_seasons: pd.DataFrame) -> pd.DataFrame:
    """Left-join external metrics onto the player-season table as ext_* columns.

    Match order: nba_player_id + season, then normalized player_name + season.
    Unmatched external rows are printed so they can be fixed in the CSV.
    """
    ext = load_defense_metrics()
    if ext is None:
        return player_seasons
    ext = ext.copy()
    value_cols = [c for c in ext.columns if c not in ("season", "nba_player_id", "player_name", "source")]
    ext["norm"] = ext["player_name"].map(normalize)

    ps = player_seasons.copy()
    ps["norm"] = ps["PLAYER_NAME"].map(normalize)
    ext["PLAYER_ID"] = pd.NA
    if "nba_player_id" in ext:
        ext["PLAYER_ID"] = ext["nba_player_id"]
    by_name = ps.drop_duplicates(["SEASON", "norm"], keep=False).set_index(["SEASON", "norm"])["PLAYER_ID"]
    need = ext["PLAYER_ID"].isna()
    keys = list(zip(ext.loc[need, "season"], ext.loc[need, "norm"]))
    ext.loc[need, "PLAYER_ID"] = [by_name.get(k, pd.NA) for k in keys]

    unmatched = ext[ext["PLAYER_ID"].isna()]
    if len(unmatched):
        print(f"external: {len(unmatched)} rows did not match a player-season:")
        print(unmatched[["season", "player_name"]].head(30).to_string(index=False))
    ext = ext.dropna(subset=["PLAYER_ID"]).astype({"PLAYER_ID": "int64"})
    ext = ext.rename(columns={"season": "SEASON", **{c: f"ext_{c}" for c in value_cols}})
    out = ps.merge(ext[["PLAYER_ID", "SEASON"] + [f"ext_{c}" for c in value_cols]],
                   on=["PLAYER_ID", "SEASON"], how="left")
    return out.drop(columns="norm")
