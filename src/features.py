"""Feature table for archetype classification.

Turns data/processed/player_seasons.parquet (521 columns) into the ~45 metrics the
archetype rules in config/archetypes.yaml refer to, one row per player-season.

    .venv/Scripts/python -m src.features      -> data/processed/player_features.parquet

Conventions: rates are 0-1 fractions; *_p100 = per 100 player possessions;
play-type frequencies = share of the player's possessions (Synergy POSS_PCT).
DARKO / D-RAPM come from data/external (see src.external); NaN where a player has none.
"""
import numpy as np
import pandas as pd
import yaml

from src.config import ROOT, path

RULES = yaml.safe_load((ROOT / "config" / "archetypes.yaml").read_text(encoding="utf-8"))
ID_COLS = ["PLAYER_ID", "SEASON", "PLAYER_NAME", "teams", "MIN", "GP", "qualified",
           "position_group", "frontcourt_share"]


def _div(a, b):
    return a / b.where(b > 0)


def league_averages(team_seasons: pd.DataFrame) -> pd.DataFrame:
    """League-wide 3P%, TS% and average team games per season from team totals."""
    g = team_seasons.groupby("SEASON")[["FG3M", "FG3A", "PTS", "FGA", "FTA"]].sum()
    return pd.DataFrame({
        "lg_3p": g["FG3M"] / g["FG3A"],
        "lg_ts": g["PTS"] / (2 * (g["FGA"] + 0.44 * g["FTA"])),
        "lg_games": team_seasons.groupby("SEASON")["GP"].mean(),   # 82, or fewer in 2019-21
    }).reset_index()


def matchup_difficulty(ps: pd.DataFrame, pairs: pd.DataFrame) -> pd.Series:
    """Possession-weighted average quality of the offensive players a defender guarded.

    Quality = DARKO offensive DPM of the matched player if available (ext_darko_odpm),
    otherwise their usage rate.
    Returns a Series indexed by (PLAYER_ID, SEASON).
    """
    qual_col = "ext_darko_odpm" if "ext_darko_odpm" in ps and ps["ext_darko_odpm"].notna().any() \
        else "adv_USG_PCT"
    q = ps[["PLAYER_ID", "SEASON", qual_col]].rename(columns={"PLAYER_ID": "OFF_PLAYER_ID", qual_col: "q"})
    p = pairs[["SEASON", "OFF_PLAYER_ID", "DEF_PLAYER_ID", "PARTIAL_POSS"]].merge(
        q, on=["SEASON", "OFF_PLAYER_ID"], how="inner").dropna(subset=["q"])
    p["wq"] = p["q"] * p["PARTIAL_POSS"]
    g = p.groupby(["DEF_PLAYER_ID", "SEASON"])[["wq", "PARTIAL_POSS"]].sum()
    out = (g["wq"] / g["PARTIAL_POSS"]).rename("matchup_difficulty")
    out.index = out.index.set_names(["PLAYER_ID", "SEASON"])
    return out


def team_minutes_rank(stints: pd.DataFrame) -> pd.DataFrame:
    """Rank (1 = most) of each player in total regular-season minutes on each team he
    played for; traded players keep their best rank. Returns PLAYER_ID, SEASON, team_min_rank."""
    s = stints.copy()
    s["r"] = s.groupby(["SEASON", "TEAM_ID"])["MIN"].rank(ascending=False, method="first")
    return s.groupby(["PLAYER_ID", "SEASON"])["r"].min().rename("team_min_rank").reset_index()


def build_features(ps: pd.DataFrame, team_seasons: pd.DataFrame, pairs: pd.DataFrame,
                   playoff_stints: pd.DataFrame, team_stints: pd.DataFrame) -> pd.DataFrame:
    f = ps[ID_COLS].copy()
    f = f.merge(league_averages(team_seasons), on="SEASON", how="left")
    # playoff games / minutes (used only by the role minimum, never by the archetype metrics)
    po = playoff_stints.groupby(["PLAYER_ID", "SEASON"])[["PO_GP", "PO_MIN"]].sum().reset_index()
    f = f.merge(po, on=["PLAYER_ID", "SEASON"], how="left").fillna({"PO_GP": 0, "PO_MIN": 0})
    f = f.merge(team_minutes_rank(team_stints), on=["PLAYER_ID", "SEASON"], how="left")
    f["GS"] = ps["start_GP"].fillna(0).values   # games started (blank on NBA.com = never started)
    f["start_share"] = _div(f["GS"], f["GP"])     # share of his regular-season games started (bench < 0.5)
    fga = ps["FGA"]
    # Basketball-Reference position shares (0-1), e.g. for 3&D's "not a PG or C" rule
    f["pg_share"] = ps["PG_PCT"] / 100
    f["c_share"] = ps["C_PCT"] / 100
    f["mpg"] = _div(ps["MIN"], ps["GP"])
    f["po_mpg"] = _div(f["PO_MIN"], f["PO_GP"])

    # ---- usage / creation
    f["usg"] = ps["adv_USG_PCT"]
    f["ast_pct"] = ps["adv_AST_PCT"]
    f["ast_usg"] = ps["ast_usg_ratio"]
    f["ast_to"] = ps["adv_AST_TO"]
    f["top_per_min"] = _div(ps["pt_poss_TIME_OF_POSS"], ps["MIN"])
    f["sec_per_touch"] = ps["pt_poss_AVG_SEC_PER_TOUCH"]
    f["passes_per_touch"] = _div(ps["pt_pass_PASSES_MADE"], ps["pt_poss_TOUCHES"])
    f["pot_ast_p100"] = ps["pt_pass_POTENTIAL_AST_p100"]
    f["unast_fgm"] = ps["scr_PCT_UAST_FGM"]
    f["unast_fgm_nonrim"] = ps["unast_fgm_pct_nonrim"]
    f["ast_fgm"] = ps["scr_PCT_AST_FGM"]
    f["ast_2pm"] = ps["scr_PCT_AST_2PM"]
    f["ast_3pm"] = ps["scr_PCT_AST_3PM"]

    # ---- scoring
    f["pts_p100"] = ps["p100_PTS"]
    f["ts"] = ps["adv_TS_PCT"]
    f["rel_ts"] = f["ts"] - f["lg_ts"]
    f["ft_rate"] = _div(ps["FTA"], fga)
    f["ft_pct"] = _div(ps["FTM"], ps["FTA"])
    f["pullup_fga_share"] = _div(ps["pt_pu_PULL_UP_FGA"], fga)
    f["drives_p100"] = ps["pt_drv_DRIVES_p100"]

    # ---- shooting
    k = RULES["stab_3p_prior_attempts"]
    f["fg3a_rate"] = ps["fg3a_rate"]
    f["fg3a_p100"] = ps["fg3a_per100"]
    f["stab_3p"] = (ps["FG3M"] + k * f["lg_3p"]) / (ps["FG3A"] + k)
    f["lg_stab_3p"] = f["lg_3p"]          # league average used by 'LG-x' thresholds
    f["rel_3p"] = f["stab_3p"] - f["lg_3p"]
    f["cs_share"] = _div(ps["pt_cs_CATCH_SHOOT_FGA"], fga)
    # NBA.com leaves catch-and-shoot 3PA blank (not 0) for players with no 3PA at all.
    f["cs_3pa_p100"] = ps["pt_cs_CATCH_SHOOT_FG3A_p100"].mask(ps["FG3A"].eq(0) & ps["adv_POSS"].gt(0), 0.0)
    f["corner3_share"] = ps["corner3_share"]
    f["ra_fga_share"] = ps["ra_fga_share"]
    # FG% in the restricted area (finishing at the rim); blank under 25 attempts (too noisy)
    f["ra_fg_pct"] = ps["zone_RA_FG_PCT"].where(ps["zone_RA_FGA"] >= 25)

    # ---- play types (share of player's possessions; NaN where unknown, e.g. 2023-24 spot-up)
    for name, code in [("iso_freq", "iso"), ("prbh_freq", "prbh"), ("rollman_freq", "prrm"),
                       ("offscreen_freq", "offscr"), ("handoff_freq", "hoff"), ("spot_freq", "spot")]:
        f[name] = ps[f"syn_{code}_POSS_PCT"]
    f["prbh_iso_freq"] = f["prbh_freq"] + f["iso_freq"]

    # ---- rebounding / interior
    f["dreb_pct"] = ps["adv_DREB_PCT"]
    f["oreb_pct"] = ps["adv_OREB_PCT"]
    f["contested_reb_share"] = ps["pt_reb_REB_CONTEST_PCT"]
    f["blk_p100"] = ps["p100_BLK"]
    f["stl_p100"] = ps["p100_STL"]
    f["rim_fg_pct_allowed"] = ps["rim_DEF_RIM_FG_PCT"]
    f["rim_contests_p100"] = ps["rim_DEF_RIM_FGA_p100"]
    f["rim_fg_vs_exp"] = ps["lt6_LT_06_PCT"] - ps["lt6_NS_LT_06_PCT"]
    f["opp_fg_vs_exp"] = ps["dov_PCT_PLUSMINUS"]

    # ---- hustle (NBA hustle 2016-17+; pbpstats charges / loose-ball fouls every season)
    f["deflections_p100"] = ps["hus_DEFLECTIONS_p100"]
    f["loose_balls_p100"] = ps["hus_LOOSE_BALLS_RECOVERED_p100"]
    f["screen_ast_p100"] = ps["hus_SCREEN_ASSISTS_p100"]
    f["box_outs_p100"] = ps["hus_BOX_OUTS_p100"]                 # 2016-17+
    f["drib_per_touch"] = ps["pt_poss_AVG_DRIB_PER_TOUCH"]
    f["charges_p100"] = ps["pbp_ChargeFoulsDrawn_p100"]
    f["loose_ball_fouls_p100"] = ps["pbp_LooseBallFoulsDrawn_p100"]

    # ---- matchups (2017-18+)
    mu = ps[["mu_pct_G", "mu_pct_F", "mu_pct_C"]]
    f["pos_versatility"] = 1 - (mu ** 2).sum(axis=1, min_count=1)
    md = matchup_difficulty(ps, pairs)
    f = f.merge(md.reset_index(), on=["PLAYER_ID", "SEASON"], how="left")

    # ---- external plus-minus (DARKO / D-RAPM)
    for c in ("ext_darko_ddpm", "ext_d_rapm", "ext_darko_dpm", "ext_darko_odpm"):
        f[c] = ps[c].values if c in ps else np.nan
    return f


def main() -> None:
    proc = path("processed")
    ps = pd.read_parquet(proc / "player_seasons.parquet")
    ts = pd.read_parquet(proc / "team_seasons.parquet")
    pairs = pd.read_parquet(proc / "matchup_pairs.parquet",
                            columns=["SEASON", "OFF_PLAYER_ID", "DEF_PLAYER_ID", "PARTIAL_POSS"])
    po = pd.read_parquet(proc / "player_playoff_stints.parquet")
    stints = pd.read_parquet(proc / "player_team_stints.parquet")
    f = build_features(ps, ts, pairs, po, stints)
    assert len(f) == len(ps) and not f.duplicated(["PLAYER_ID", "SEASON"]).any()
    f.to_parquet(proc / "player_features.parquet", index=False)
    print(f"player_features: {len(f):,} rows x {f.shape[1]} cols")


if __name__ == "__main__":
    main()
