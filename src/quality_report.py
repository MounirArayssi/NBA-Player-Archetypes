"""Data quality report for data/processed/player_seasons.parquet.

    .venv/Scripts/python -m src.quality_report

Prints the report and saves it to reports/data_quality.md. Sections:
  1. Rows / qualified players per season
  2. Missing-value rates by season (source-group summary + full per-column table)
  3. Synergy: share of qualified players not listed per play type
  4. Basketball-Reference matching
  5. Spot checks for selected players
  6. Playoff results (champions, finalists) from team_seasons.parquet
  7. Automatic warnings
"""
import re

import numpy as np
import pandas as pd

from src.collect.playtypes import CODES
from src.config import ROOT, endpoints, path

OUT = ROOT / "reports" / "data_quality.md"

SPOT_PLAYERS = ["Draymond Green", "Derrick White", "Kevin Durant", "Duncan Robinson",
                "Brook Lopez", "Nikola Jokić", "Rudy Gobert"]
SPOT_TARGETS = ["2015-16", "2018-19", "2023-24"]

# Source groups for the missing-value summary: name -> column regex.
GROUPS = {
    "base totals": r"^(GP|MIN|PTS|FGA|FG3A|FTA|AST|TOV|STL|BLK|REB)$",
    "per 100": r"^p100_",
    "advanced": r"^adv_",
    "usage share": r"^usg_",
    "scoring splits": r"^scr_",
    "misc": r"^misc_",
    "shot zones": r"^zone_",
    "tracking: possessions": r"^pt_poss_",
    "tracking: passing": r"^pt_pass_",
    "tracking: drives": r"^pt_drv_",
    "tracking: catch&shoot": r"^pt_cs_",
    "tracking: pull-up": r"^pt_pu_",
    "tracking: rebounding": r"^pt_reb_",
    "rim protection": r"^rim_",
    "defense <6ft": r"^lt6_",
    "defense overall vs exp.": r"^dov_",
    "pbpstats (counts)": r"^pbp_(?!.*PctAssisted)",
    "play types (POSS)": r"^syn_[a-z]+_POSS$",
    "hustle": r"^hus_",
    "matchups": r"^mu_",
    "BBRef positions": r"^(PG|SG|SF|PF|C)_PCT$",
    "external defense": r"^ext_",
}


def md_table(df: pd.DataFrame, index=True, floatfmt="{:.1f}") -> str:
    """Small markdown table writer (avoids the optional 'tabulate' dependency)."""
    d = df.reset_index() if index else df.copy()
    cols = [str(c) for c in d.columns]

    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if pd.isna(v) else floatfmt.format(v)
        return "" if v is None or (not isinstance(v, str) and pd.isna(v)) else str(v)

    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in d.itertuples(index=False)]
    return "\n".join(lines)


def missing_pct(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """% missing per column (rows) by season (columns)."""
    return (df[cols].isna().groupby(df["SEASON"]).mean().T * 100)


# ------------------------------------------------------------------ sections
def section_counts(ps: pd.DataFrame) -> str:
    q = ps[ps["qualified"]]
    t = pd.DataFrame({
        "players": ps.groupby("SEASON").size(),
        "qualified": q.groupby("SEASON").size(),
        "min threshold": ps.groupby("SEASON")["min_threshold"].first().round(0),
        "traded (n_teams>1)": ps[ps["n_teams"] > 1].groupby("SEASON").size(),
        "qual. frontcourt": q[q["position_group"] == "frontcourt"].groupby("SEASON").size(),
        "qual. perimeter": q[q["position_group"] == "perimeter"].groupby("SEASON").size(),
    }).fillna(0).astype(int)
    total = t.sum().to_frame("TOTAL").T
    total["min threshold"] = ""
    return "## 1. Rows and qualified players per season\n\n" + md_table(pd.concat([t, total]))


def section_missing(ps: pd.DataFrame) -> str:
    out = ["## 2. Missing-value rates by season (%)",
           "Source-group average of column missing rates. Left: all players. "
           "Right: qualified players only. 100 = source not available that season.\n"]
    for label, df in (("All players", ps), ("Qualified players", ps[ps["qualified"]])):
        rows = {}
        for g, rx in GROUPS.items():
            cols = [c for c in ps.columns if re.search(rx, c)]
            if cols:
                rows[g] = missing_pct(df, cols).mean()
        out.append(f"### {label}\n\n" + md_table(pd.DataFrame(rows).T, floatfmt="{:.0f}"))

    num = [c for c in ps.columns if c not in ("SEASON", "PLAYER_ID")]
    full = missing_pct(ps[ps["qualified"]], num)
    full = full[full.max(axis=1) > 0]  # only columns with any gap
    out.append("### Per-column detail (qualified players; columns with any missing value)\n\n"
               "<details><summary>Show table</summary>\n\n" + md_table(full, floatfmt="{:.0f}")
               + "\n\n</details>")
    return "\n\n".join(out)


def section_synergy(ps: pd.DataFrame) -> str:
    q = ps[ps["qualified"]]
    cells = {}
    for pt, code in CODES.items():
        flag = q[f"syn_{code}_listed"]
        zero = (flag == False).groupby(q["SEASON"]).mean() * 100  # noqa: E712 (nullable bool)
        unknown = flag.isna().groupby(q["SEASON"]).mean() * 100
        cells[pt] = [f"{z:.0f}" + (f" (+{u:.0f} unknown)" if u > 0 else "")
                     for z, u in zip(zero, unknown)]
    t = pd.DataFrame(cells, index=sorted(q["SEASON"].unique()))
    return ("## 3. Play types: % of qualified players NOT listed (filled with 0 possessions)\n\n"
            "Synergy only lists players above a minimum-possession floor per play type. "
            "High values for e.g. PRRollman / Postup are expected (guards rarely roll or post). "
            "'unknown' = NBA.com's player list is known to be incomplete for that season/type "
            "(endpoints.yaml synergy.incomplete_player_data), so unlisted players are left missing, not 0.\n\n"
            + md_table(t))


def section_bbref(ps: pd.DataFrame) -> str:
    t = ps.groupby(["SEASON", "bbref_match_method"]).size().unstack(fill_value=0)
    out = ["## 4. Basketball-Reference position matching", md_table(t)]
    un = pd.read_csv(ROOT / "reports" / "unmatched_bbref.csv")
    out.append(f"**Unmatched rows (reports/unmatched_bbref.csv): {len(un)}**")
    if len(un):
        out.append(md_table(un, index=False))
    fb = ps[ps["bbref_match_method"] != "name"][
        ["SEASON", "bbref_match_method", "bbref_name", "PLAYER_NAME", "bbref_MP", "MIN"]]
    out.append("Non-exact matches (check by eye):\n\n" + md_table(fb, index=False, floatfmt="{:.0f}"))
    return "\n\n".join(out)


def _pick_seasons(rows: pd.DataFrame) -> list[str]:
    """For each target season pick the nearest qualified season (no repeats)."""
    avail = rows.loc[rows["qualified"], "SEASON"].tolist() or rows["SEASON"].tolist()
    chosen = []
    for t in SPOT_TARGETS:
        rest = [s for s in avail if s not in chosen]
        if rest:
            chosen.append(min(rest, key=lambda s: abs(int(s[:4]) - int(t[:4]))))
    return sorted(set(chosen))


def section_spot(ps: pd.DataFrame) -> str:
    out = ["## 5. Spot checks",
           "Rates are fractions (0.25 = 25%); *_p100 = per 100 player possessions; "
           "positions are BBRef % of minutes."]
    for name in SPOT_PLAYERS:
        rows = ps[ps["PLAYER_NAME"] == name]
        if rows.empty:
            out.append(f"### {name}\nNOT FOUND")
            continue
        r = rows[rows["SEASON"].isin(_pick_seasons(rows))].set_index("SEASON")
        syn_cols = {code: f"syn_{code}_POSS_PCT" for code in CODES.values()}

        def top3(row):
            vals = {k: row[c] for k, c in syn_cols.items() if pd.notna(row.get(c))}
            top = sorted(vals.items(), key=lambda kv: -kv[1])[:3]
            return ", ".join(f"{k} {v:.0%}" for k, v in top)

        view = pd.DataFrame({
            "team(s)": r["teams"], "MIN": r["MIN"].round(0), "qualified": r["qualified"],
            "PG/SG/SF/PF/C %": r[["PG_PCT", "SG_PCT", "SF_PCT", "PF_PCT", "C_PCT"]].astype("Int64").astype(str).agg("/".join, axis=1),
            "group": r["position_group"],
            "USG%": r["adv_USG_PCT"], "AST%": r["adv_AST_PCT"], "TS%": r["adv_TS_PCT"],
            "AST/USG": r["ast_usg_ratio"],
            "3PA rate": r["fg3a_rate"], "3PA/100": r["fg3a_per100"],
            "corner3 share": r["corner3_share"], "RA FGA share": r["ra_fga_share"],
            "%FGM unassisted": r["scr_PCT_UAST_FGM"],
            "%FGM unast. outside rim": r["unast_fgm_pct_nonrim"],
            "touches/100": r["pt_poss_TOUCHES_p100"], "sec/touch": r["pt_poss_AVG_SEC_PER_TOUCH"],
            "pot. AST/100": r["pt_pass_POTENTIAL_AST_p100"], "drives/100": r["pt_drv_DRIVES_p100"],
            "C&S 3PA/100": r["pt_cs_CATCH_SHOOT_FG3A_p100"],
            "top play types": r.apply(top3, axis=1),
            "rim contests/100": r["rim_DEF_RIM_FGA_p100"], "opp FG% at rim": r["rim_DEF_RIM_FG_PCT"],
            "BLK/100": r["p100_BLK"], "STL/100": r["p100_STL"],
            "opp FG% vs exp. (all)": r["dov_PCT_PLUSMINUS"],
            "deflections/100": r.get("hus_DEFLECTIONS_p100"), "screen ast/100": r.get("hus_SCREEN_ASSISTS_p100"),
            "charges drawn/100": r["pbp_ChargeFoulsDrawn_p100"],
            "contested reb share": r["pt_reb_REB_CONTEST_PCT"],
            "guarding G/F/C": r[["mu_pct_G", "mu_pct_F", "mu_pct_C"]].apply(
                lambda x: "" if x.isna().all() else "/".join(f"{v:.0%}" for v in x), axis=1),
        }).T
        out.append(f"### {name}\n\n" + md_table(view, floatfmt="{:.3g}"))
    return "\n\n".join(out)


def section_playoffs() -> str:
    ts = pd.read_parquet(path("processed") / "team_seasons.parquet")
    st = pd.read_parquet(path("processed") / "player_playoff_stints.parquet")
    ts["W_PCT"] = ts["W"] / ts["GP"]
    rows = []
    for s, g in ts.groupby("SEASON"):
        champ = g[g["CHAMPION"]].iloc[0]
        runner = g[g["FINALIST"] & ~g["CHAMPION"]].iloc[0]
        top7 = (st[(st["SEASON"] == s) & (st["TEAM_ID"] == champ["TEAM_ID"])]
                .nlargest(7, "PO_MIN")["PLAYER_NAME"].tolist())
        rows.append({"season": s, "champion": champ["TEAM_NAME"],
                     "champ W-L": f"{champ['W']}-{champ['L']}", "finalist": runner["TEAM_NAME"],
                     "playoff teams": int(g["MADE_PLAYOFFS"].sum()),
                     "teams win% >= .610": int((g["W_PCT"] >= 0.610).sum()),
                     "won 1+ series": int((g["PO_SERIES_WON"] >= 1).sum()),
                     "champion top 7 by playoff minutes": ", ".join(top7)})
    return ("## 6. Playoff results (from NBA.com playoff game logs; play-in excluded)\n\n"
            + md_table(pd.DataFrame(rows), index=False))


def code_is_incomplete(play_type: str, season: str) -> bool:
    inc = endpoints()["synergy"].get("incomplete_player_data", {}) or {}
    return play_type in inc.get(season, [])


def section_warnings(ps: pd.DataFrame) -> str:
    w = []
    notes = ["- Known/expected: `adv_TM_TOV_PCT` and `adv_E_TOV_PCT` are on a 0-100 scale "
             "(NBA.com convention); every other *_PCT column is a 0-1 fraction.",
             "- Known/expected: eFG% / TS% above 1 occur only in tiny samples (e.g. 2-for-2 on 3s), "
             "so range checks below use qualified players only.",
             "- Known/expected (not range-checked): `*_PCT_PLUSMINUS` are signed differences; "
             "`pt_reb_*_CHANCE_PCT_ADJ` (NBA.com adjusted rebound chance %) can slightly exceed 1; "
             "`pt_drv_DRIVE_PTS_PCT` is not a 0-1 share."]
    q_ps = ps[ps["qualified"]]
    # Fractions that should lie in [0, 1]
    frac_cols = [c for c in ps.select_dtypes("number").columns
                 if "PCT" in c and "TOV_PCT" not in c[-8:] and "PLUSMINUS" not in c
                 and not c.endswith("CHANCE_PCT_ADJ") and c != "pt_drv_DRIVE_PTS_PCT"
                 and c not in ("PG_PCT", "SG_PCT", "SF_PCT", "PF_PCT", "C_PCT")]
    for c in frac_cols:
        bad = q_ps[(q_ps[c] < 0) | (q_ps[c] > 1.0001)]
        if len(bad):
            w.append(f"- `{c}`: {len(bad)} values outside [0, 1] (e.g. {bad[c].iloc[0]:.3f}, "
                     f"{bad['PLAYER_NAME'].iloc[0]} {bad['SEASON'].iloc[0]})")
    # Negative counts (skip ratings / plus-minus style columns)
    signed = re.compile(r"RATING|PLUS_MINUS|PLUSMINUS|NET|PIE|DIFF|_RANK|FANTASY|^ext_")
    for c in ps.select_dtypes("number").columns:
        if signed.search(c) or c in frac_cols:
            continue
        n = int((ps[c] < 0).sum())
        if n:
            w.append(f"- `{c}`: {n} negative values")
    # BBRef vs NBA minutes
    diff = (ps["bbref_MP"] - ps["MIN"]).abs()
    bad = ps[(diff > 0.02 * ps["MIN"]) & (diff > 20)]
    if len(bad):
        w.append(f"- {len(bad)} player-seasons where BBRef minutes differ from NBA.com by >2% and >20 min: "
                 + ", ".join(f"{r.PLAYER_NAME} {r.SEASON}" for r in bad.head(10).itertuples()))
    # Position shares sum
    s = ps[["PG_PCT", "SG_PCT", "SF_PCT", "PF_PCT", "C_PCT"]].sum(axis=1)
    bad = ps[(s < 97) | (s > 103)]
    if len(bad):
        w.append(f"- {len(bad)} player-seasons whose position % sum is outside 97-103")
    # Coverage jumps: a group's missing rate (qualified) much higher than both neighbours
    q = ps[ps["qualified"]]
    for g, rx in GROUPS.items():
        cols = [c for c in ps.columns if re.search(rx, c)]
        if not cols:
            continue
        m = missing_pct(q, cols).mean()
        vals = m.values
        for i in range(1, len(vals) - 1):
            if vals[i] - max(vals[i - 1], vals[i + 1]) > 10 and max(vals[i - 1], vals[i + 1]) < 50:
                w.append(f"- {g}: missing rate jumps to {vals[i]:.0f}% in {m.index[i]} "
                         f"(neighbours {vals[i - 1]:.0f}% / {vals[i + 1]:.0f}%)")
    # Synergy: share of qualified players unlisted jumps vs neighbouring seasons
    for pt, code in CODES.items():
        # Unlisted = known 0 or unknown; a jump here means NBA.com dropped players.
        un = (q_ps[f"syn_{code}_listed"] != True).fillna(True).astype(bool)  # noqa: E712
        un = un.groupby(q_ps["SEASON"]).mean() * 100
        v = un.values
        for i in range(1, len(v) - 1):
            if v[i] - max(v[i - 1], v[i + 1]) > 8:
                w.append(f"- Synergy {pt}: {v[i]:.0f}% of qualified players unlisted in {un.index[i]} "
                         f"(neighbours {v[i - 1]:.0f}% / {v[i + 1]:.0f}%) - NBA.com player-level data "
                         "looks incomplete that season"
                         + (" [handled: unlisted left missing]" if code_is_incomplete(pt, un.index[i]) else
                            " [NOT handled: add to endpoints.yaml synergy.incomplete_player_data]"))
    return ("## 7. Automatic warnings\n\n" + "\n".join(notes) + "\n\n"
            + ("\n".join(w) if w else "No other warnings."))


def main() -> None:
    ps = pd.read_parquet(path("processed") / "player_seasons.parquet")
    header = (f"# Data quality report - player_seasons.parquet\n\n"
              f"{len(ps):,} player-seasons x {ps.shape[1]} columns; "
              f"{int(ps['qualified'].sum()):,} qualified; seasons {ps['SEASON'].min()} to {ps['SEASON'].max()}.")
    report = "\n\n".join([header, section_counts(ps), section_missing(ps), section_synergy(ps),
                          section_bbref(ps), section_spot(ps), section_playoffs(), section_warnings(ps)]) + "\n"
    OUT.write_text(report, encoding="utf-8")
    # Terminal: everything except the very wide per-column detail table.
    print(re.sub(r"<details>.*?</details>", "(per-column table: see reports/data_quality.md)",
                 report, flags=re.S))
    print(f"\nSaved {OUT}")


if __name__ == "__main__":
    main()
