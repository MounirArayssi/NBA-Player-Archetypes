"""Merge every cached source into the processed tables.

    .venv/Scripts/python -m src.build_player_seasons

Reads only cached raw data (run src.fetch_all first). Writes to data/processed/:

    player_seasons.parquet      one row per (PLAYER_ID, SEASON)  <- main table
    player_team_stints.parquet  player x team x season (games, minutes, dates)
    matchup_pairs.parquet       every offense x defense pairing, 2017-18+
    team_seasons.parquet        team totals per season + playoff results
    player_playoff_stints.parquet  player x team x season playoff games / minutes

Column prefixes in player_seasons:
    (none)  base totals, Basketball-Reference positions, derived columns
    p100_   per-100-possession box score     adv_  advanced (USG%, AST%, TS%, POSS, ...)
    usg_    share-of-team stats               scr_  assisted / unassisted scoring splits
    misc_   paint / fast-break / 2nd-chance   zone_ shot zones (RA, C3, ...)
    pt_*    player tracking (pt_reb_ = rebounding)  rim_ / lt6_ rim protection
    dov_    overall defense vs expected       pbp_  pbpstats.com totals (via pbpstats.com)
    syn_<type>_  Synergy play types           hus_  hustle (2016-17+)
    mu_     matchups (2017-18+)               ext_  external defense metrics (if provided)
    *_p100  season total converted to per 100 possessions
"""
import numpy as np
import pandas as pd

from src import external
from src.collect import (bbref_positions, defense, general, hustle, matchups, pbpstats, playoffs,
                         playtypes, shot_locations, teams, tracking)
from src.collect.nba_common import load
from src.config import all_seasons, path, settings

# Season totals converted to per-100 possessions (value / adv_POSS * 100).
PER100_COLS = [
    "pt_poss_TOUCHES", "pt_poss_TIME_OF_POSS", "pt_poss_FRONT_CT_TOUCHES", "pt_poss_ELBOW_TOUCHES",
    "pt_poss_POST_TOUCHES", "pt_poss_PAINT_TOUCHES",
    "pt_pass_PASSES_MADE", "pt_pass_POTENTIAL_AST", "pt_pass_AST_PTS_CREATED", "pt_pass_SECONDARY_AST",
    "pt_drv_DRIVES", "pt_drv_DRIVE_FGA", "pt_drv_DRIVE_PASSES",
    "pt_cs_CATCH_SHOOT_FGA", "pt_cs_CATCH_SHOOT_FG3A", "pt_pu_PULL_UP_FGA", "pt_pu_PULL_UP_FG3A",
    "rim_DEF_RIM_FGA", "lt6_FGA_LT_06",
    "hus_DEFLECTIONS", "hus_SCREEN_ASSISTS", "hus_SCREEN_AST_PTS", "hus_LOOSE_BALLS_RECOVERED",
    "hus_CHARGES_DRAWN", "hus_CONTESTED_SHOTS", "hus_CONTESTED_SHOTS_2PT", "hus_CONTESTED_SHOTS_3PT",
    "hus_BOX_OUTS",
    "pt_reb_REB_CONTEST",
    "pbp_ChargeFoulsDrawn", "pbp_LooseBallFoulsDrawn", "pbp_OffensiveFoulsDrawn",
] + [f"syn_{c}_POSS" for c in playtypes.CODES.values()]


def _safe_div(a, b):
    return a / b.where(b > 0)


def build_season(season: str, bbref: pd.DataFrame, stints: pd.DataFrame) -> pd.DataFrame:
    """All sources for one season, joined onto base totals by PLAYER_ID."""
    df = general.load_season(season)
    n = len(df)
    df.insert(0, "SEASON", season)

    # Teams played for (ordered by first game) from the stints table.
    st = stints[stints["SEASON"] == season]
    tm = st.groupby("PLAYER_ID").agg(n_teams=("TEAM_ID", "nunique"),
                                     teams=("TEAM_ABBREVIATION", "/".join)).reset_index()
    df = df.merge(tm, on="PLAYER_ID", how="left")

    for loader in (shot_locations.load_season, tracking.load_season, defense.load_season,
                   playtypes.load_season, hustle.load_season, matchups.load_rollup,
                   pbpstats.load_season):
        part = loader(season)
        if part is not None:
            df = df.merge(part, on="PLAYER_ID", how="left")

    pos = bbref[bbref["SEASON"] == season].drop(columns=["SEASON"]).rename(
        columns={"match_method": "bbref_match_method"})
    df = df.merge(pos, on="PLAYER_ID", how="left")

    if len(df) != n or df["PLAYER_ID"].duplicated().any():
        raise RuntimeError(f"{season}: a join changed the row count ({n} -> {len(df)})")
    return df


def add_derived(df: pd.DataFrame, team_seasons: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # --- positions (BBRef % of minutes, 0-100)
    df["frontcourt_share"] = (df["PF_PCT"] + df["C_PCT"]) / 100
    df["position_group"] = np.where(df["frontcourt_share"] > 0.5, "frontcourt", "perimeter")
    df.loc[df["frontcourt_share"].isna(), "position_group"] = pd.NA

    # --- shooting profile
    df["fg3a_rate"] = _safe_div(df["FG3A"], df["FGA"])
    df["fg3a_per100"] = df["p100_FG3A"]
    df["ra_fga_share"] = _safe_div(df["zone_RA_FGA"], df["FGA"])
    df["corner3_share"] = _safe_div(df["zone_C3_FGA"], df["FG3A"])

    # --- creation
    df["ast_usg_ratio"] = _safe_div(df["adv_AST_PCT"], df["adv_USG_PCT"])
    # Unassisted share of made FGs outside the rim (< 4 ft), from pbpstats zone splits:
    #   (all makes - assisted makes - unassisted rim makes) / (all makes - rim makes)
    fgm = df["pbp_FG2M"] + df["pbp_FG3M"]
    ast_fgm = df["pbp_PtsAssisted2s"] / 2 + df["pbp_PtsAssisted3s"] / 3
    unast_rim = df["pbp_AtRimFGM"] * (1 - df["pbp_AtRimPctAssisted"].fillna(0))
    # clip: floating-point noise gives ~-1e-15 for bigs with zero unassisted non-rim makes
    df["unast_fgm_pct_nonrim"] = _safe_div(fgm - ast_fgm - unast_rim, fgm - df["pbp_AtRimFGM"]).clip(0, 1)

    # --- season totals -> per 100 possessions (player's own possessions played)
    for c in PER100_COLS:
        if c in df:
            df[f"{c}_p100"] = _safe_div(df[c], df["adv_POSS"]) * 100

    # --- qualified flag: MIN >= 500, scaled by league-average team games / 82
    q = settings()["qualification"]
    gp = team_seasons.groupby("SEASON")["GP"].mean()
    scale = pd.Series(1.0, index=gp.index)
    for s in q["scaled_seasons"]:
        if s in gp:
            scale[s] = gp[s] / 82
    df["min_threshold"] = df["SEASON"].map(scale) * q["min_minutes"]
    df["qualified"] = df["MIN"] >= df["min_threshold"]
    return df


def main() -> None:
    seasons = all_seasons()
    out_dir = path("processed")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Loading stints, team totals, BBRef positions ...")
    stints = pd.concat([teams.load_stints(s) for s in seasons], ignore_index=True)
    team_seasons = pd.concat([teams.load_team_totals(s) for s in seasons], ignore_index=True)

    # Playoff results onto team seasons (non-playoff teams: 0 series, flags False).
    po_res = pd.concat([r for r in (playoffs.load_results(s) for s in seasons) if r is not None],
                       ignore_index=True)
    team_seasons = team_seasons.merge(po_res.drop(columns="TEAM_ABBREVIATION"),
                                      on=["SEASON", "TEAM_ID"], how="left")
    team_seasons["MADE_PLAYOFFS"] = team_seasons["PO_SERIES"].notna()
    for c in ("PO_SERIES", "PO_SERIES_WON", "PO_GAMES", "PO_WINS", "PO_ROUND_REACHED"):
        team_seasons[c] = team_seasons[c].fillna(0).astype(int)
    for c in ("FINALIST", "CHAMPION"):
        team_seasons[c] = team_seasons[c].fillna(False).astype(bool)
    po_stints = pd.concat([x for x in (playoffs.load_stints(s) for s in seasons) if x is not None],
                          ignore_index=True)
    nba_by_season = {s: load("base_totals", s) for s in seasons}
    bbref = bbref_positions.build_all(seasons, nba_by_season)
    bbref = bbref[["SEASON", "PLAYER_ID", "bbref_id", "bbref_name", "bbref_pos", "bbref_G", "bbref_MP",
                   "PG_PCT", "SG_PCT", "SF_PCT", "PF_PCT", "C_PCT", "match_method"]]

    print("Merging seasons ...")
    ps = pd.concat([build_season(s, bbref, stints) for s in seasons], ignore_index=True)
    ps = playtypes.fill_unlisted(ps)
    ps = add_derived(ps, team_seasons)
    ps = external.attach(ps)

    # Final integrity checks.
    assert not ps.duplicated(["PLAYER_ID", "SEASON"]).any(), "duplicate player-seasons"
    assert len(ps) == sum(len(v) for v in nba_by_season.values()), "row count != base totals"
    missing_pos = ps["C_PCT"].isna().sum()
    assert missing_pos == 0, f"{missing_pos} player-seasons have no BBRef position"

    ps.to_parquet(out_dir / "player_seasons.parquet", index=False)
    stints.to_parquet(out_dir / "player_team_stints.parquet", index=False)
    team_seasons.to_parquet(out_dir / "team_seasons.parquet", index=False)
    po_stints.to_parquet(out_dir / "player_playoff_stints.parquet", index=False)
    assert team_seasons.groupby("SEASON")["CHAMPION"].sum().eq(1).all(), "each season needs one champion"
    pairs = [p for p in (matchups.load_pairs(s) for s in seasons) if p is not None]
    pd.concat(pairs, ignore_index=True).to_parquet(out_dir / "matchup_pairs.parquet", index=False)

    print(f"player_seasons: {len(ps):,} rows x {ps.shape[1]} cols, "
          f"{int(ps['qualified'].sum()):,} qualified")
    print(f"player_team_stints: {len(stints):,} rows | matchup_pairs: {sum(map(len, pairs)):,} rows")
    print(f"Wrote to {out_dir}")


if __name__ == "__main__":
    main()
