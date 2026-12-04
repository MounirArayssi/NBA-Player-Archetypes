"""Which archetypes successful teams use, compared with the league.

    .venv/Scripts/python -m src.team_report   -> reports/team_report.md

Unit: a rotation spot (top 7 per team-season, data/processed/team_rotations.parquet).
Each spot counts once; a player with two labels counts toward both. Leans / Role Player /
No label are shown too, so a column of a tier sums to more than 100% only via multi-labels.

"Clear" = the league share falls outside the tier's 90% range, found by resampling whole
teams (bootstrap), so a single great team can't create a pattern on its own.

Sections:
  1. Share of rotation spots per label, by tier vs league (with clear flags)
  2. Average number of each label per top 7, by tier
  3. Teams with at least N of a label: Contender vs Rest vs league
  4. Multi-label combinations by tier
  5. No-DARKO check: section 1 redone with the defense scores built without plus-minus
  6. Quality and skill of label holders by tier (skill = without DARKO)
  7. Every champion's top 7
"""
import numpy as np
import pandas as pd

from src.classify import ARCH, build_archetypes, has_label
from src.config import ROOT, path
from src.quality_report import md_table
from src.rotations import TIER_ORDER, build_rotations

OUT = ROOT / "reports" / "team_report.md"
LABELS = [s["label"] for s in ARCH.values()]
STATUS = ["Leans", "Role Player", "No label"]
COLS = LABELS + STATUS
TEAM = ["TEAM_ID", "SEASON"]
N_BOOT = 1000
AT_LEAST = [("Defensive Specialist", 2), ("Defensive Specialist", 3), ("3&D", 2),
            ("Offensive Engine", 1), ("Interior Anchor", 1), ("Connector", 2), ("Scoring Creator", 2)]


# ----------------------------------------------------------------- helpers
def label_flags(rot: pd.DataFrame) -> pd.DataFrame:
    """One True/False column per label and per status (Leans / Role Player / No label)."""
    for lab in LABELS:
        rot[lab] = has_label(rot["labels"], lab)
    for st in STATUS:
        rot[st] = rot["label_status"].eq(st)
    return rot


def tier_groups(rot: pd.DataFrame) -> dict:
    """League, each tier, and the Contender reporting group."""
    g = {"League": rot}
    for t in TIER_ORDER:
        g[t] = rot[rot["tier"] == t]
        if t == "Conf finalist":
            g["Contender"] = rot[rot["contender"]]
    return g


def team_bootstrap(d: pd.DataFrame, seed: int = 0) -> tuple[pd.Series, pd.Series]:
    """5th / 95th percentile of each label share (%) when whole teams are resampled."""
    rng = np.random.default_rng(seed)
    parts = [x[COLS].to_numpy(float) for _, x in d.groupby(TEAM)]
    sims = [np.vstack([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean(0)
            for _ in range(N_BOOT)]
    sims = pd.DataFrame(sims, columns=COLS) * 100
    return sims.quantile(0.05), sims.quantile(0.95)


def share_table(rot: pd.DataFrame) -> pd.DataFrame:
    """% of rotation spots with each label, per group; ↑ / ↓ = clearly above / below league."""
    groups = tier_groups(rot)
    league = 100 * rot[COLS].mean()
    out = pd.DataFrame({"League": league.round(1).astype(str)})
    for name, d in groups.items():
        if name == "League":
            continue
        share = 100 * d[COLS].mean()
        lo, hi = team_bootstrap(d)
        flag = np.where(lo > league, " ↑", np.where(hi < league, " ↓", ""))
        out[name] = share.round(1).astype(str) + flag
    out.loc["spots"] = [str(len(d)) for d in groups.values()]
    out.loc["teams"] = [str(d.groupby(TEAM).ngroups) for d in groups.values()]
    out.index.name = "label"
    return out


def team_counts(rot: pd.DataFrame) -> pd.DataFrame:
    """Number of each label in every team's top 7, with the team's tier."""
    return rot.groupby(TEAM + ["tier", "contender"])[COLS].sum().reset_index()


# ----------------------------------------------------------------- sections
def section_shares(rot: pd.DataFrame) -> str:
    return ("## 1. Share of rotation spots by tier\n\n"
            "% of top-7 spots holding each label. ↑ / ↓ = clearly above / below the league "
            "(league share outside the tier's 90% team-bootstrap range). Champion and Finalist "
            "are 13 teams each, so only big gaps show as clear there.\n\n"
            + md_table(share_table(rot)))


def section_per_team(teams: pd.DataFrame) -> str:
    avg = teams.groupby("tier")[COLS].mean().reindex(TIER_ORDER).T
    avg["Contender"] = teams[teams["contender"]][COLS].mean()
    avg["League"] = teams[COLS].mean()
    avg.index.name = "label"
    return ("## 2. Average number per top 7\n\n"
            + md_table(avg[["League"] + TIER_ORDER[:3] + ["Contender"] + TIER_ORDER[3:]], floatfmt="{:.2f}"))


def section_at_least(teams: pd.DataFrame) -> str:
    rows = []
    for lab, n in AT_LEAST:
        has = teams[lab] >= n
        rows.append({"teams with": f"{n}+ {lab}", "Champion": 100 * has[teams["tier"] == "Champion"].mean(),
                     "Contender": 100 * has[teams["contender"]].mean(),
                     "Successful": 100 * has[teams["tier"] == "Successful"].mean(),
                     "Rest": 100 * has[teams["tier"] == "Rest"].mean(), "League": 100 * has.mean()})
    defenders = teams[["Defensive Specialist", "Interior Anchor", "3&D"]].sum(axis=1)
    has = (teams["Offensive Engine"] >= 1) & (defenders >= 3)
    rows.append({"teams with": "Engine + 3+ defenders (DS / IA / 3&D)",
                 "Champion": 100 * has[teams["tier"] == "Champion"].mean(),
                 "Contender": 100 * has[teams["contender"]].mean(),
                 "Successful": 100 * has[teams["tier"] == "Successful"].mean(),
                 "Rest": 100 * has[teams["tier"] == "Rest"].mean(), "League": 100 * has.mean()})
    return "## 3. Teams with at least N (% of teams)\n\n" + md_table(pd.DataFrame(rows), index=False, floatfmt="{:.0f}")


def section_combos(rot: pd.DataFrame, top: int = 12) -> str:
    multi = rot[rot["n_labels"] >= 2]
    combos = multi["labels"].value_counts().head(top).index
    out = pd.DataFrame(index=combos)
    for name, d in tier_groups(rot).items():
        if name in ("Champion", "Finalist", "Conf finalist"):
            continue
        out[name] = 100 * d["labels"].value_counts().reindex(combos).fillna(0) / len(d)
    out.index.name = "labels"
    return ("## 4. Multi-label players (% of rotation spots)\n\n"
            f"The {top} most common combinations league-wide.\n\n" + md_table(out, floatfmt="{:.1f}"))


def section_no_darko(rot: pd.DataFrame) -> str:
    """Redo section 1's defense rows with archetypes built without DARKO / D-RAPM."""
    alt = build_archetypes(pd.read_parquet(path("processed") / "player_features.parquet"), use_plus_minus=False)
    rot2 = label_flags(build_rotations(alt)[0])
    moved = (rot.set_index(["PLAYER_ID", "TEAM_ID", "SEASON"])["labels"]
             != rot2.set_index(["PLAYER_ID", "TEAM_ID", "SEASON"])["labels"]).sum()
    keep = ["Defensive Specialist", "3&D", "Interior Anchor", "Connector", "Role Player", "spots"]
    a, b = share_table(rot).loc[keep], share_table(rot2).loc[keep]
    cols = ["League", "Champion", "Contender", "Successful", "Rest"]
    both = pd.concat({"with DARKO": a[cols], "without": b[cols]}, axis=1)
    both.columns = [f"{c} ({k})" for k, c in both.columns]
    both.index.name = "label"
    both = both[[f"{c} ({k})" for c in cols for k in ("with DARKO", "without")]]
    return ("## 5. Check: defense without DARKO\n\n"
            "DARKO's defensive plus-minus partly credits a player for his team's results, which "
            "could build \"good teams have more defenders\" into the data. Here every player is "
            "re-classified with the defense scores made from tracking + matchup data only "
            f"(def_impact = tracking, def_3d = matchup + tracking). {moved} of {len(rot):,} "
            "rotation spots change labels. If the ↑ flags survive, the pattern is not "
            "coming from plus-minus.\n\n" + md_table(both))


def section_quality(rot: pd.DataFrame) -> str:
    """Median quality and skill of rotation players holding each label, by tier."""
    a = pd.read_parquet(path("processed") / "player_archetypes.parquet")
    keys = {s["label"]: k for k, s in ARCH.items()}
    cols = [f"{p}_{k}" for p in ("quality", "skill") for k in keys.values()]
    r = rot.merge(a[["PLAYER_ID", "SEASON"] + cols], on=["PLAYER_ID", "SEASON"], how="left")
    rows = []
    for lab, k in keys.items():
        h = r[r[lab]]
        row = {"label": lab}
        for name, d in (("League", h), ("Contender", h[h["contender"]]),
                        ("Successful", h[h["tier"] == "Successful"]), ("Rest", h[h["tier"] == "Rest"])):
            row[f"{name} quality"] = d[f"quality_{k}"].median()
            row[f"{name} skill"] = d[f"skill_{k}"].median()
        rows.append(row)
    return ("## 6. How good are they? Quality and skill by tier\n\n"
            "Median of rotation players holding each label. Quality includes DARKO (which partly "
            "credits team results); skill does not. A gap that holds in skill is not coming from "
            "plus-minus.\n\n" + md_table(pd.DataFrame(rows), index=False, floatfmt="{:.0f}"))


def section_champions(rot: pd.DataFrame) -> str:
    out = ["## 7. Champion rotations"]
    champs = rot[rot["tier"] == "Champion"]
    for (season, team), d in champs.groupby(["SEASON", "TEAM_NAME"]):
        d = d.sort_values("rot_rank")
        show = np.where(d["labels"] != "", d["labels"],
                        np.where(d["label_status"] == "Leans", "Leans " + d["leans"].fillna(""), d["label_status"]))
        out.append(f"**{season} {team}**: " + "; ".join(f"{n} ({s})" for n, s in zip(d["PLAYER_NAME"], show)))
    return "\n\n".join(out)


def main() -> None:
    rot = label_flags(pd.read_parquet(path("processed") / "team_rotations.parquet"))
    teams = team_counts(rot)
    out = ["# Team report: archetypes by team tier",
           f"{teams.shape[0]} team-seasons, 2013-14 to 2025-26; top-7 rotations "
           "(see README: Team rotations). Tiers: Champion > Finalist > Conf finalist > "
           "Successful (50-win pace or won a series) > Rest. Contender = top three tiers.",
           section_shares(rot), section_per_team(teams), section_at_least(teams),
           section_combos(rot), section_no_darko(rot), section_quality(rot), section_champions(rot)]
    OUT.write_text("\n\n".join(out) + "\n", encoding="utf-8")
    print("\n\n".join(out[:3] + out[6:8]))
    print(f"\nSaved {OUT}")


if __name__ == "__main__":
    main()
