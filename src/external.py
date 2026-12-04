"""Externally sourced impact metrics (DARKO, D-RAPM). These are NOT scraped:
download them yourself and drop them in data/external/.

1. DARKO (darko.app leaderboard -> Time Machine -> last day of the regular season
   -> Download CSV), one file per season, season at the end of the file name:

       data/external/darko_eos/darko-dpm-leaderboard_18-19.csv

   Columns used: 'NBA ID', 'Player', 'DPM', 'ODPM', 'DDPM'  ->  ext_darko_dpm /
   ext_darko_odpm / ext_darko_ddpm. Values like '+1.6' and '—' are handled.
   (The opening-day files in data/external/ are preseason projections and are
   NOT used here; a warning is printed if a file in darko_eos looks preseason.)

2. Optional extra metrics (e.g. D-RAPM) in data/external/defense_metrics.csv:

       season          required  'YYYY-YY', e.g. '2018-19'
       player_name     required  used to match when nba_player_id is blank
       nba_player_id   optional  NBA.com PLAYER_ID (matched first when present)
       d_rapm, ...     any numeric column -> ext_<name>

If nothing is present the pipeline simply skips this step.
"""
import re

import pandas as pd

from src.collect.bbref_positions import normalize
from src.config import path

DARKO_DIR = "darko_eos"
DARKO_COLS = {"NBA ID": "nba_player_id", "Player": "player_name",
              "DPM": "darko_dpm", "ODPM": "darko_odpm", "DDPM": "darko_ddpm"}
OTHER_FILE = "defense_metrics.csv"


def _season_from_filename(name: str) -> str:
    """'..._18-19.csv' -> '2018-19'."""
    m = re.search(r"(\d{2})-(\d{2})\.csv$", name)
    if not m:
        raise ValueError(f"{name}: put the season at the end of the file name, e.g. _18-19.csv")
    return f"20{m.group(1)}-{m.group(2)}"


def _number(s: pd.Series) -> pd.Series:
    """'+1.6' / '-0.4' / '—' -> float."""
    return pd.to_numeric(s.astype(str).str.replace("+", "", regex=False), errors="coerce")


def load_darko() -> pd.DataFrame | None:
    files = sorted((path("external") / DARKO_DIR).glob("*.csv"))
    if not files:
        return None
    frames = []
    for f in files:
        season = _season_from_filename(f.name)
        d = pd.read_csv(f, encoding="utf-8-sig")
        # Sanity check: an end-of-season export has 'Market as of' dates late in the season.
        asof = pd.to_datetime(d.get("Market as of"), errors="coerce").max()
        if pd.notna(asof) and asof < pd.Timestamp(f"{season[:4]}-12-31"):
            print(f"WARNING {f.name}: latest 'Market as of' is {asof.date()} -> looks like a "
                  "preseason file, not end of season")
        d = d[list(DARKO_COLS)].rename(columns=DARKO_COLS)
        for c in ("darko_dpm", "darko_odpm", "darko_ddpm"):
            d[c] = _number(d[c])
        d["season"] = season
        frames.append(d)
    return pd.concat(frames, ignore_index=True)


def load_other() -> pd.DataFrame | None:
    f = path("external") / OTHER_FILE
    if not f.exists():
        return None
    df = pd.read_csv(f)
    missing = [c for c in ("season", "player_name") if c not in df.columns]
    if missing:
        raise ValueError(f"{f}: missing required columns {missing}")
    return df.drop(columns=["source"], errors="ignore")


def _attach_one(ps: pd.DataFrame, ext: pd.DataFrame, label: str) -> pd.DataFrame:
    """Left-join one external table onto the player-season table as ext_* columns.

    Match by NBA ID + season, else by normalized name + season (unique names only).
    Rows that match nobody are reported (usually players under the 500-min bar
    don't matter; the count is printed so nothing is lost silently).
    """
    value_cols = [c for c in ext.columns if c not in ("season", "nba_player_id", "player_name")]
    ext = ext.copy()
    ext["PLAYER_ID"] = pd.to_numeric(ext.get("nba_player_id"), errors="coerce")
    need = ext["PLAYER_ID"].isna()
    if need.any():
        norm = ps.assign(norm=ps["PLAYER_NAME"].map(normalize))
        by_name = norm.drop_duplicates(["SEASON", "norm"], keep=False).set_index(["SEASON", "norm"])["PLAYER_ID"]
        keys = zip(ext.loc[need, "season"], ext.loc[need, "player_name"].map(normalize))
        ext.loc[need, "PLAYER_ID"] = [by_name.get(k, pd.NA) for k in keys]
    ext = ext.dropna(subset=["PLAYER_ID"]).astype({"PLAYER_ID": "int64"})
    ext = ext.rename(columns={"season": "SEASON", **{c: f"ext_{c}" for c in value_cols}})
    ext = ext.drop_duplicates(["PLAYER_ID", "SEASON"])
    out = ps.merge(ext[["PLAYER_ID", "SEASON"] + [f"ext_{c}" for c in value_cols]],
                   on=["PLAYER_ID", "SEASON"], how="left")
    hit = out[f"ext_{value_cols[0]}"].notna()
    q = out["qualified"] if "qualified" in out else pd.Series(True, index=out.index)
    print(f"external {label}: matched {hit.sum():,} player-seasons "
          f"({hit[q].mean():.0%} of qualified)")
    return out


def attach(player_seasons: pd.DataFrame) -> pd.DataFrame:
    out = player_seasons
    darko = load_darko()
    if darko is not None:
        out = _attach_one(out, darko, "DARKO")
    other = load_other()
    if other is not None:
        out = _attach_one(out, other, OTHER_FILE)
    return out
