"""Validation report for the archetype classification.

    .venv/Scripts/python -m src.archetype_report   -> reports/archetype_report.md

Sections:
  1. Role minimum
  2. Fixed 2018-19 reference cutoffs (actual values)
  3. Gate bottlenecks: pass rate of each gate among qualified players (2018-19)
  4. Players passing all gates per archetype per season
  5. Labels per season, incl. Leans X / Role Player
  6. Spot checks (agreed players, 3 seasons each)
  7. Top fits per archetype, 2018-19
  8. Quality: elite cutoffs, top 5 by quality (2018-19 and latest season), eras summary
"""
import numpy as np
import pandas as pd

from src.classify import (ARCH, LABEL, REF_SEASON, RULES, add_connector_profile, add_defensive_impact,
                          add_shooter_movement, eval_gate, has_label, threshold)
from src.config import ROOT, path
from src.quality_report import md_table

OUT = ROOT / "reports" / "archetype_report.md"
SPOT = ["Draymond Green", "Derrick White", "Kevin Durant", "Duncan Robinson", "Brook Lopez",
        "Nikola Jokić", "Rudy Gobert"]
SPOT_SEASONS = ["2015-16", "2018-19", "2023-24"]


def gate_text(g) -> str:
    """A gate written out in one line, e.g. 'usg >= P75 OR (start_share < 0.5 AND ...)'."""
    if "group" in g:
        return f"group = {g['group']}"
    if "any" in g:
        return " OR ".join(f"({gate_text(x)})" if "all" in x else gate_text(x) for x in g["any"])
    if "all" in g:
        return " AND ".join(gate_text(x) for x in g["all"])
    if "at_least" in g:
        return f"{g['at_least']} of: " + "; ".join(gate_text(x) for x in g["of"])
    return f"{g['metric']} {g['op']} {g['threshold']}"


def section_role_minimum(q: pd.DataFrame) -> str:
    rm = RULES["role_minimum"]
    below = q["primary"] == "below_minimum"
    return ("## 1. Role minimum\n\n"
            f"Regular-season + playoff GP >= {rm['games_share']:.0%} of the season, and >= {rm['mpg']} MPG "
            f"in the regular season or in the playoffs (>= {rm['playoff_min_games']} playoff games), or top "
            f"{rm['team_rank']} on the team in minutes (with >= {rm['team_rank_min_mpg']} MPG), or "
            f">= {rm['starts_share']:.0%} of the season's games started. {int(below.sum()):,} qualified "
            f"player-seasons ({below.mean():.0%}) fall below it and are labelled *Below minimum* (fit scores kept).")


def section_labels(q: pd.DataFrame) -> list[str]:
    """Label counts per season (one player can be in several columns) + leans by archetype."""
    lab = pd.DataFrame({LABEL[x]: has_label(q["labels"], LABEL[x]).groupby(q["SEASON"]).sum() for x in ARCH})
    g = q.groupby("SEASON")
    lab["2+ labels"] = g["n_labels"].apply(lambda s: int((s >= 2).sum()))
    for col, key in (("Leans X", "leans"), ("Role Player", "role_player"), ("Below minimum", "below_minimum")):
        lab[col] = g["primary"].apply(lambda s, k=key: int((s == k).sum()))
    lc = q.loc[q["primary"] == "leans", "leans"].str.split(" / ").explode().value_counts()
    return ["## 5. Labels per season (label groups: one offense, one defense, any hybrids)\n\n"
            "Offense: Engine > Scoring Creator / Facilitator (higher fit) > Pure Shooter / "
            "Stretch Big (higher fit). Defense: Interior Anchor > Defensive Specialist. "
            "Hybrid: 3&D and Connector both kept. Section 4 has everyone who qualifies.\n\n"
            "Leans X = no archetype, but one requirement missed by <= "
            f"{RULES['leftovers']['lean_max_gap']} percentile points. Role Player = the rest.\n\n"
            + md_table(lab, floatfmt="{:.0f}"),
            "Leans by archetype (all seasons): " + ", ".join(f"{k} {v}" for k, v in lc.items())]


def section_spot_checks(a: pd.DataFrame) -> list[str]:
    out = ["## 6. Spot checks"]
    for name in SPOT:
        r = a[(a["PLAYER_NAME"] == name) & a["SEASON"].isin(SPOT_SEASONS) & a["qualified"]]
        if r.empty:
            continue
        view = pd.DataFrame({
            "primary": r["primary_label"].values,
            "labels": r["labels"].fillna("").values,
            "plays like": r["plays_like"].fillna("").values,
            "eligible": r["eligible_labels"].fillna("").values,
            "top 3 fits": [", ".join(f"{LABEL[x]} {row[f'fit_{x}']:.0f}" for x in
                                     sorted(ARCH, key=lambda x: -np.nan_to_num(row[f"fit_{x}"], nan=-1))[:3])
                           for _, row in r.iterrows()],
        }, index=r["SEASON"].values).T
        out.append(f"### {name}\n\n" + md_table(view))
    return out


def section_quality(q: pd.DataFrame) -> str:
    """Elite cutoffs + top 5 label holders by quality for the reference and latest season."""
    cfg = RULES["quality"]
    latest = q["SEASON"].max()
    rows, tops = [], []
    for x in ARCH:
        h = q[has_label(q["labels"], LABEL[x])]
        rows.append({"archetype": LABEL[x], "label holders": len(h),
                     "elite cutoff": h[f"quality_{x}"].quantile(1 - cfg["elite_top"]),
                     "elite": int(h[f"elite_{x}"].sum()), "median quality": h[f"quality_{x}"].median(),
                     "median skill": h[f"skill_{x}"].median(),
                     "fit-quality corr": h[f"fit_{x}"].corr(h[f"quality_{x}"])})
        for season in (REF_SEASON, latest):
            t = h[h["SEASON"] == season].nlargest(5, f"quality_{x}")
            tops.append(f"- **{LABEL[x]} {season}**: " + ", ".join(
                f"{n} {v:.0f}" + ("*" if e else "")
                for n, v, e in zip(t["PLAYER_NAME"], t[f"quality_{x}"], t[f"elite_{x}"])))
    era_file = path("processed") / "player_eras.parquet"
    era_txt = ""
    if era_file.exists():
        eras = pd.read_parquet(era_file)
        era_txt = (f"\n\nEras (`player_eras.parquet`, run `src.eras`): {len(eras):,} eras for "
                   f"{eras['PLAYER_ID'].nunique():,} players; {(eras['seasons_held'] == 1).mean():.0%} last one "
                   "season. Per track: " + ", ".join(f"{k} {v}" for k, v in eras["track"].value_counts().items()) + ".")
    return ("## 8. Quality (how good he is at the role)\n\n"
            f"quality = {cfg['impact_weight']:.0%} impact (DARKO total DPM percentile) + "
            f"{cfg['skill_weight']:.0%} skill (archetype skill metrics, `quality` in archetypes.yaml). "
            f"Elite = top {cfg['elite_top']:.0%} of label holders, all seasons pooled. "
            "Blank when DARKO is missing.\n\n"
            + md_table(pd.DataFrame(rows), index=False, floatfmt="{:.1f}")
            + "\n\nTop 5 label holders by quality (* = elite):\n\n" + "\n".join(tops) + era_txt)


def main() -> None:
    proc = path("processed")
    a = pd.read_parquet(proc / "player_archetypes.parquet")
    f = add_shooter_movement(add_connector_profile(add_defensive_impact(pd.read_parquet(proc / "player_features.parquet"))))
    q = a[a["qualified"]]
    out = ["# Archetype classification report",
           f"{len(q):,} qualified player-seasons, 2013-14 to 2025-26.",
           section_role_minimum(q)]

    # 2. REF cutoffs
    rows = [{"archetype": LABEL[arch], "gate": gate_text(g),
             "2018-19 value": round(threshold(f, g["metric"], g["threshold"]).iloc[0], 3)}
            for arch, spec in ARCH.items() for g in spec["gates"]
            if "threshold" in g and "REF" in str(g["threshold"])]
    out.append("## 2. Fixed reference cutoffs (qualified 2018-19 players)\n\n"
               + md_table(pd.DataFrame(rows), index=False, floatfmt="{:.3f}"))

    # 3. gate bottlenecks for the reference season
    fs = f[f["qualified"] & (f["SEASON"] == REF_SEASON)]
    rows = [{"archetype": LABEL[arch], "gate": gate_text(g), "pass %": 100 * eval_gate(fs, g).mean()}
            for arch, spec in ARCH.items() for g in spec["gates"]]
    out.append(f"## 3. Gate pass rates, qualified {REF_SEASON} players\n\n"
               "Each gate on its own; the archetype needs all of them.\n\n"
               + md_table(pd.DataFrame(rows), index=False, floatfmt="{:.0f}"))

    # 4. eligible per season
    t = pd.DataFrame({LABEL[x]: q.groupby("SEASON")[f"elig_{x}"].sum().astype(int) for x in ARCH})
    out.append("## 4. Players passing all gates, per season\n\n" + md_table(t))

    out += section_labels(q)
    out += section_spot_checks(a)

    # 7. top fits per archetype among eligible, reference season
    out.append(f"## 7. Top 8 eligible players by fit, {REF_SEASON}")
    s = q[q["SEASON"] == REF_SEASON]
    for x in ARCH:
        e = s[s[f"elig_{x}"].fillna(False)].nlargest(8, f"fit_{x}")
        out.append(f"- **{LABEL[x]}**: " + ", ".join(f"{n} ({v:.0f})" for n, v in zip(e["PLAYER_NAME"], e[f"fit_{x}"])))

    out.append(section_quality(q))
    OUT.write_text("\n\n".join(out) + "\n", encoding="utf-8")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
