"""Look up one player: labels per season, or why he does / doesn't qualify for an archetype.

    .venv/Scripts/python -m src.player "Jayson Tatum"
    .venv/Scripts/python -m src.player "tatum" --archetype "scoring creator" --season 2018-19

Read-only (uses player_features + player_archetypes; run src.classify first). Names match
without accents or case, and a part of the name is enough if it is unique.
Archetype: key (scoring_creator), label (Scoring Creator) or a unique start ("scor").
"""
import argparse
import sys

import numpy as np
import pandas as pd
from unidecode import unidecode

from src.archetype_report import gate_text
from src.classify import (ARCH, LABEL, add_connector_profile, add_defensive_impact, add_shooter_movement,
                          eval_gate, gate_gap, meets_role_minimum, threshold)
from src.config import path

SHORT = {"offensive_engine": "ENG", "scoring_creator": "SC", "facilitator": "FAC", "three_and_d": "3&D",
         "interior_anchor": "IA", "stretch_big": "SB", "defensive_specialist": "DS", "connector": "CON",
         "pure_shooter": "PS"}


def _norm(s: str) -> str:
    return unidecode(str(s)).lower().strip()


def find_player(a: pd.DataFrame, name: str) -> int:
    """PLAYER_ID for a (partial, accent-free) name; exits with a list if not unique."""
    names = a.drop_duplicates("PLAYER_ID").set_index("PLAYER_ID")["PLAYER_NAME"]
    key = _norm(name)
    exact = names[names.map(_norm) == key]
    hits = exact if len(exact) else names[names.map(_norm).str.contains(key, regex=False)]
    if len(hits) == 1:
        return hits.index[0]
    sys.exit(f"No player matches {name!r}." if hits.empty else
             f"{name!r} matches {len(hits)} players: " + ", ".join(sorted(hits.head(15))))


def find_archetype(name: str) -> str:
    key = _norm(name).replace("_", " ")
    for a in ARCH:
        if key in (a.replace("_", " "), _norm(LABEL[a]), SHORT[a].lower(), SHORT[a].lower().replace("&", "")):
            return a
    starts = [a for a in ARCH if _norm(LABEL[a]).startswith(key)]
    if len(starts) == 1:
        return starts[0]
    sys.exit(f"Unknown archetype {name!r}. Use one of: " + ", ".join(LABEL.values()))


def fmt(v) -> str:
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "–"
    return f"{v:.3f}" if abs(v) < 10 else f"{v:.1f}"


# ----------------------------------------------------------------- views
def seasons_view(a: pd.DataFrame) -> None:
    """One line per season (labels, leans, plays like) + fit and quality per archetype."""
    a = a.sort_values("SEASON")
    print(f"\n{a['PLAYER_NAME'].iloc[-1]}: labels per season\n")
    for _, r in a.iterrows():
        if not r["qualified"]:
            label = "not qualified (< 500 min)"
        else:
            label = r["labels"] or r["primary_label"]
            if isinstance(r["plays_like"], str):
                label += f"  (plays like {r['plays_like']})"
        print(f"  {r['SEASON']}  {str(r['teams']):<8} {r['mpg']:5.1f} mpg   {label}")

    q = a[a["qualified"]]
    if q.empty:
        return
    for kind in ("fit", "quality"):
        t = pd.DataFrame({SHORT[x]: q[f"{kind}_{x}"].round(0) for x in ARCH})
        t.index = q["SEASON"]
        print(f"\n{kind} (0-100){' – blank without DARKO' if kind == 'quality' else ''}\n")
        print(t.to_string(na_rep="–", float_format=lambda v: f"{v:.0f}"))


def gate_lines(f: pd.DataFrame, i, g: dict, depth: int = 1) -> list[str]:
    """Pass/fail lines for one gate (and its parts) for row i."""
    ok = bool(eval_gate(f, g).loc[i])
    gap = gate_gap(f, g).loc[i]
    pad = "  " * depth
    mark = "✓" if ok else "✗"
    miss = "" if ok else ("  (can't pass: wrong position / no data)" if np.isinf(gap)
                          else f"  missed by {gap:.1f} pct pts")
    if "metric" in g:
        cut = threshold(f, g["metric"], g["threshold"]).loc[i]
        return [f"{pad}{mark} {gate_text(g):<42} his {fmt(f.at[i, g['metric']]):>7}   "
                f"needs {g['op']} {fmt(cut)}{miss}"]
    head = {"any": "any of", "all": "all of"}.get(next(iter(g)), "")
    if "at_least" in g:
        head = f"at least {g['at_least']} of"
    if "group" in g:
        return [f"{pad}{mark} position group = {g['group']} (his: {f.at[i, 'position_group']}){miss}"]
    out = [f"{pad}{mark} {head}:{miss}"]
    for part in g.get("any") or g.get("all") or g.get("of"):
        out += gate_lines(f, i, part, depth + 1)
    return out


def archetype_view(f: pd.DataFrame, a: pd.DataFrame, arch: str) -> None:
    """Every requirement of `arch` for each of the player's qualified seasons."""
    role_ok = meets_role_minimum(f)
    for i, r in a[a["qualified"]].sort_values("SEASON").iterrows():
        gates = ARCH[arch]["gates"]
        missed = sum(not bool(eval_gate(f, g).loc[i]) for g in gates)
        elig = bool(r[f"elig_{arch}"])
        status = "ELIGIBLE" if elig else f"not eligible ({missed} requirement{'s' * (missed != 1)} missed)"
        print(f"\n{LABEL[arch]} – {r['PLAYER_NAME']} {r['SEASON']}: {status}")
        print(f"  labelled: {r['labels'] or r['primary_label']}   fit {fmt(r[f'fit_{arch}'])}   "
              f"quality {fmt(r[f'quality_{arch}'])}")
        if not role_ok.loc[i]:
            print("  ✗ role minimum not met (too few games / minutes for a label)")
        for g in gates:
            print("\n".join(gate_lines(f, i, g)))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name", help="player name (part of it is fine)")
    p.add_argument("--archetype", "-a", help="show every requirement of this archetype")
    p.add_argument("--season", "-s", help="e.g. 2018-19 (default: all his seasons)")
    args = p.parse_args()

    proc = path("processed")
    a = pd.read_parquet(proc / "player_archetypes.parquet")
    pid = find_player(a, args.name)
    rows = a[a["PLAYER_ID"] == pid]
    if args.season:
        rows = rows[rows["SEASON"] == args.season]
        if rows.empty:
            sys.exit(f"No {args.season} season for {a.loc[a['PLAYER_ID'] == pid, 'PLAYER_NAME'].iloc[0]}.")

    if not args.archetype:
        seasons_view(rows)
        return
    # thresholds are season percentiles, so the full feature table is needed
    f = add_shooter_movement(add_connector_profile(add_defensive_impact(pd.read_parquet(proc / "player_features.parquet"))))
    archetype_view(f, rows, find_archetype(args.archetype))


if __name__ == "__main__":
    main()
