"""Each team's rotation (top 7) with the players' archetype labels.

    .venv/Scripts/python -m src.rotations   -> data/processed/team_rotations.parquet

Rule (config/settings.yaml `rotations`):
  - only minutes played FOR that team count (a traded player has a row per team);
  - weight = share of the team's regular-season minutes, and for playoff teams
    (1 - playoff_weight) * regular-season share + playoff_weight * playoff share;
  - the top `size` players by weight are the rotation (ties: more total minutes first).
Labels are the player's full-season labels from player_archetypes (not split by team).
Players without a label because they played too little (below the role minimum, or not
qualified at all) keep their rotation slot with label status "No label".

Team tier (config/settings.yaml `tiers`): the highest tier the team reaches,
Champion > Finalist > Conf finalist > Successful (wins/games >= 50/82 or won a series) > Rest.
`contender` = Champion / Finalist / Conf finalist, a bigger group for reporting.
"""
import pandas as pd

from src.config import path, settings

CFG = settings()["rotations"]
TIERS = settings()["tiers"]
TIER_ORDER = ["Champion", "Finalist", "Conf finalist", "Successful", "Rest"]
KEY = ["PLAYER_ID", "TEAM_ID", "SEASON"]
TEAM = ["TEAM_ID", "SEASON"]
TEAM_RESULT = ["TEAM_NAME", "W", "L", "W_PCT", "MADE_PLAYOFFS", "PO_SERIES_WON",
               "PO_ROUND_REACHED", "PO_ROUND_NAME", "FINALIST", "CHAMPION"]


def team_minutes() -> pd.DataFrame:
    """Regular-season + playoff minutes per player per team (outer join: a player can
    appear in only one of the two, e.g. a playoff-only call-up)."""
    proc = path("processed")
    rs = pd.read_parquet(proc / "player_team_stints.parquet")
    po = pd.read_parquet(proc / "player_playoff_stints.parquet")
    m = rs[KEY + ["PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "MIN"]].merge(
        po[KEY + ["PLAYER_NAME", "TEAM_ABBREVIATION", "PO_GP", "PO_MIN"]],
        on=KEY, how="outer", suffixes=("", "_po"))
    for c in ["PLAYER_NAME", "TEAM_ABBREVIATION"]:
        m[c] = m[c].fillna(m.pop(f"{c}_po"))
    return m.fillna({"GP": 0, "MIN": 0, "PO_GP": 0, "PO_MIN": 0})


def rotation_weight(m: pd.DataFrame) -> pd.DataFrame:
    """Add rs_share, po_share (NaN for non-playoff teams) and the blended weight."""
    g = m.groupby(TEAM)
    m["rs_share"] = m["MIN"] / g["MIN"].transform("sum")
    po_total = g["PO_MIN"].transform("sum")
    m["po_share"] = (m["PO_MIN"] / po_total).where(po_total > 0)
    w = CFG["playoff_weight"]
    m["weight"] = m["rs_share"].where(m["po_share"].isna(), (1 - w) * m["rs_share"] + w * m["po_share"])
    return m


def rank_rotation(m: pd.DataFrame) -> pd.DataFrame:
    """Rank players within each team-season by weight; keep the top `size`."""
    m["total_min"] = m["MIN"] + m["PO_MIN"]
    m = m.sort_values(TEAM + ["weight", "total_min"], ascending=[True, True, False, False])
    m["rot_rank"] = m.groupby(TEAM).cumcount() + 1
    return m[m["rot_rank"] <= CFG["size"]].copy()


def attach_labels(rot: pd.DataFrame, a: pd.DataFrame) -> pd.DataFrame:
    """Full-season archetype labels (a = player_archetypes); too few minutes -> 'No label'."""
    cols = ["primary", "primary_label", "labels", "n_labels", "leans", "plays_like", "qualified"]
    rot = rot.merge(a[["PLAYER_ID", "SEASON"] + cols], on=["PLAYER_ID", "SEASON"], how="left")
    no_label = rot["primary"].isna() | (rot["qualified"] != True) | (rot["primary"] == "below_minimum")  # noqa: E712
    # Labelled (1+ archetype) / Leans / Role Player / No label
    rot["label_status"] = rot["primary"].map({"leans": "Leans", "role_player": "Role Player"}).fillna("Labelled")
    rot.loc[no_label, "label_status"] = "No label"
    rot.loc[no_label, ["labels", "primary_label"]] = ["", "No label"]
    rot["n_labels"] = rot["n_labels"].where(~no_label, 0).fillna(0).astype(int)
    return rot.drop(columns="qualified")


def team_tier(ts: pd.DataFrame) -> pd.DataFrame:
    """Add `tier`, `tier_rank` (1 = Champion ... 5 = Rest) and `contender` to team seasons."""
    win_share = ts["W"] / (ts["W"] + ts["L"])
    successful = (win_share >= TIERS["wins_per_82"] / 82) | (ts["PO_SERIES_WON"] >= TIERS["min_series_won"])
    ts["tier"] = "Rest"                                   # assigned lowest first, so higher tiers win
    ts.loc[successful, "tier"] = "Successful"
    ts.loc[ts["PO_ROUND_REACHED"] >= 3, "tier"] = "Conf finalist"
    ts.loc[ts["FINALIST"].astype(bool), "tier"] = "Finalist"
    ts.loc[ts["CHAMPION"].astype(bool), "tier"] = "Champion"
    ts["tier_rank"] = ts["tier"].map({t: i + 1 for i, t in enumerate(TIER_ORDER)})
    ts["contender"] = ts["tier"].isin(TIERS["contender"])
    return ts


def build_rotations(a: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(team_rotations, team seasons with tiers). `a` = a player_archetypes table; default
    is the saved one (the team report passes an alternative, e.g. without DARKO)."""
    proc = path("processed")
    if a is None:
        a = pd.read_parquet(proc / "player_archetypes.parquet")
    rot = attach_labels(rank_rotation(rotation_weight(team_minutes())), a)
    ts = team_tier(pd.read_parquet(proc / "team_seasons.parquet"))
    rot = rot.merge(ts[TEAM + TEAM_RESULT + ["tier", "tier_rank", "contender"]], on=TEAM, how="left")
    order = ["SEASON", "TEAM_ID", "TEAM_ABBREVIATION", "TEAM_NAME", "rot_rank", "PLAYER_ID", "PLAYER_NAME",
             "GP", "MIN", "PO_GP", "PO_MIN", "rs_share", "po_share", "weight", "label_status",
             "primary", "primary_label", "labels", "n_labels", "leans", "plays_like"]
    order += ["tier", "tier_rank", "contender"] + [c for c in TEAM_RESULT if c != "TEAM_NAME"]
    rot = rot[order].sort_values(["SEASON", "TEAM_ABBREVIATION", "rot_rank"])
    return rot.reset_index(drop=True), ts


def main() -> None:
    proc = path("processed")
    rot, ts = build_rotations()
    rot.to_parquet(proc / "team_rotations.parquet", index=False)

    n_teams = rot.groupby(TEAM).ngroups
    short = rot.groupby(TEAM).size().lt(CFG["size"]).sum()
    traded = rot.groupby(["PLAYER_ID", "SEASON"])["TEAM_ID"].nunique().gt(1).sum()
    print(f"team_rotations: {len(rot):,} rows, {n_teams} team-seasons ({short} with < {CFG['size']} players)")
    print("label status:", rot["label_status"].value_counts().to_dict())
    print(f"players in two teams' rotations in one season: {traded}")
    print("teams per tier:", ts["tier"].value_counts().reindex(TIER_ORDER).to_dict(),
          f"| contenders: {int(ts['contender'].sum())}")


if __name__ == "__main__":
    main()
