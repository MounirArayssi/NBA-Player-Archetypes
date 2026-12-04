"""Numbers pack for Post 1, "Meet the 9 archetypes".

    .venv/Scripts/python -m src.post1_numbers   -> reports/post1_numbers.md
    (run src.classify first)

Unit: a qualified player-season that holds the label (after label_groups). Leaderboards
show at most one season per player, so one player can't fill a whole list.

Sections:
  1. Overview per archetype: labelled / eligible per season, quality-elite cutoff
  2. Per archetype: top 5 by quality, top 5 by fit, most seasons with the label,
     and the best-fitting player who never passed the gates that season ("almost")
  3. Best quality label holder per season
  4. Overlap: how often players hold 2+ labels, common combinations, pair grid,
     and the players who held several labels most often
"""
import pandas as pd

from src.classify import ARCH, LABEL, RULES, has_label
from src.config import ROOT, path
from src.quality_report import md_table

OUT = ROOT / "reports" / "post1_numbers.md"
TOP = 5


def holders(q: pd.DataFrame, a: str) -> pd.DataFrame:
    """Qualified seasons holding archetype a's label."""
    return q[has_label(q["labels"], LABEL[a])]


def short(season: str) -> str:
    """'2024-25' -> '24-25'."""
    return season[2:]


def top_seasons(h: pd.DataFrame, col: str, n: int = TOP) -> str:
    """Top n seasons by col, one per player: 'Jokić 24-25 (98)'."""
    best = h.dropna(subset=[col]).sort_values(col, ascending=False).drop_duplicates("PLAYER_ID").head(n)
    return ", ".join(f"{p} {short(s)} ({v:.0f})" for p, s, v in zip(best["PLAYER_NAME"], best["SEASON"], best[col]))


def most_seasons(h: pd.DataFrame, n: int = TOP) -> str:
    """Players with the most seasons holding the label (ties at the cutoff included)."""
    counts = h.groupby("PLAYER_NAME").size().sort_values(ascending=False)
    counts = counts[counts >= counts.iloc[min(n, len(counts)) - 1]]
    return ", ".join(f"{p} {c}" for p, c in counts.items())


def almost(q: pd.DataFrame, a: str) -> str:
    """Highest fit among role players NOT eligible for a (and so without its label)."""
    pool = q[(q["primary"] != "below_minimum") & ~q[f"elig_{a}"].fillna(False)]
    r = pool.nlargest(1, f"fit_{a}").iloc[0]
    return f"{r['PLAYER_NAME']} {short(r['SEASON'])} (fit {r[f'fit_{a}']:.0f}; labelled {r['labels'] or r['primary_label']})"


# ----------------------------------------------------------------- sections
def section_overview(q: pd.DataFrame) -> str:
    n_seasons = q["SEASON"].nunique()
    rows = []
    for a in ARCH:
        h = holders(q, a)
        rows.append({"archetype": LABEL[a], "labelled / season": len(h) / n_seasons,
                     "eligible / season": q[f"elig_{a}"].sum() / n_seasons,
                     "players ever": h["PLAYER_ID"].nunique(),
                     "elite quality cutoff": h[f"quality_{a}"].quantile(1 - RULES["quality"]["elite_top"])})
    return ("## 1. Overview\n\n"
            "Labelled = holds the label after label groups (one offense, one defense, any hybrids). "
            "Eligible = passes every gate (before label groups). Elite = top "
            f"{RULES['quality']['elite_top']:.0%} of label holders by quality, all seasons pooled.\n\n"
            + md_table(pd.DataFrame(rows), index=False))


def section_cards(q: pd.DataFrame) -> str:
    out = ["## 2. Archetype cards\n\n"
           "Quality = 50% DARKO overall impact + 50% role skill (how good he is at it). "
           "Fit = how much he plays the style. One season per player in each list."]
    for a in ARCH:
        h = holders(q, a)
        out.append(f"### {LABEL[a]}\n\n"
                   f"- **Top quality:** {top_seasons(h, f'quality_{a}')}\n"
                   f"- **Top skill (no DARKO):** {top_seasons(h, f'skill_{a}')}\n"
                   f"- **Top fit:** {top_seasons(h, f'fit_{a}')}\n"
                   f"- **Most seasons:** {most_seasons(h)}\n"
                   f"- **Almost (best fit without passing the gates):** {almost(q, a)}")
    return "\n\n".join(out)


def section_leaders(q: pd.DataFrame) -> str:
    t = {}
    for a in ARCH:
        h = holders(q, a).dropna(subset=[f"quality_{a}"])
        best = h.loc[h.groupby("SEASON")[f"quality_{a}"].idxmax()]
        t[LABEL[a]] = pd.Series([f"{p} {v:.0f}" for p, v in zip(best["PLAYER_NAME"], best[f"quality_{a}"])],
                                index=best["SEASON"].values)
    df = pd.DataFrame(t)
    df.index.name = "season"
    return "## 3. Best quality label holder per season\n\n" + md_table(df.T.rename_axis("archetype"))


def section_overlap(q: pd.DataFrame) -> str:
    lab = q[q["n_labels"] > 0]
    multi = lab[lab["n_labels"] >= 2]
    combos = multi["labels"].value_counts().head(10).rename("seasons").to_frame()
    combos.index.name = "labels"

    # pair grid: seasons holding both labels (diagonal = all seasons holding the label)
    held = pd.DataFrame({LABEL[a]: has_label(lab["labels"], LABEL[a]) for a in ARCH}).astype(int)
    grid = held.T @ held
    grid.index.name = "label"

    # players with the most multi-label seasons, and their most common combination
    g = multi.groupby("PLAYER_NAME")
    players = pd.DataFrame({"multi-label seasons": g.size(),
                            "most common": g["labels"].agg(lambda s: s.value_counts().index[0])})
    players = players.sort_values("multi-label seasons", ascending=False).head(12)
    players.index.name = "player"

    # before label groups: how often a player qualifies for 2+ archetypes
    n_elig = q[[f"elig_{a}" for a in ARCH]].fillna(False).sum(axis=1)
    return ("## 4. Overlap\n\n"
            f"- {len(lab):,} labelled seasons: {len(multi):,} ({len(multi) / len(lab):.0%}) hold 2+ labels, "
            f"{(lab['n_labels'] >= 3).sum()} hold 3.\n"
            f"- Before label groups, {(n_elig >= 2).sum():,} seasons qualify for 2+ archetypes "
            f"({(n_elig >= 2).sum() / (n_elig >= 1).sum():.0%} of those qualifying for any).\n\n"
            "### Most common combinations\n\n" + md_table(combos, floatfmt="{:.0f}")
            + "\n\n### Pair grid (seasons holding both; diagonal = all seasons with the label)\n\n"
            "Offense pairs (and Interior Anchor + Defensive Specialist) are 0 by design: label groups "
            "keep one offensive and one defensive label.\n\n" + md_table(grid, floatfmt="{:.0f}")
            + "\n\n### Players who held several labels most often\n\n" + md_table(players))


def main() -> None:
    a = pd.read_parquet(path("processed") / "player_archetypes.parquet")
    q = a[a["qualified"]].copy()
    out = ["# Post 1 numbers pack: Meet the 9 archetypes",
           f"{len(q):,} qualified player-seasons, {q['SEASON'].min()} to {q['SEASON'].max()} "
           f"({q['SEASON'].nunique()} seasons). Generated by `src/post1_numbers.py`.",
           section_overview(q), section_cards(q), section_leaders(q), section_overlap(q)]
    OUT.write_text("\n\n".join(out) + "\n", encoding="utf-8")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
