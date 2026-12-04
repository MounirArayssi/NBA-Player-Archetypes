"""Collapse a player's consecutive same-label seasons into eras.

    .venv/Scripts/python -m src.eras   -> data/processed/player_eras.parquet

Per label group (config/archetypes.yaml `label_groups`): one track for the offense label,
one for the defense label, and one per hybrid label (3&D and Connector separately, since a
player can hold both). Rules (config `eras`):
  - only labelled-eligible seasons count: qualified and at or above the role minimum;
    other seasons are skipped, and up to `max_gap` skipped seasons in a row don't break
    an era;
  - absorb_blips: one season with a different label (or none) between two runs of the
    same label is absorbed into one era.
Each era row: player, group, label, first / last season, seasons held, seasons spanned,
and the average fit and quality over the seasons he actually held the label.
"""
import pandas as pd

from src.classify import ARCH, RULES
from src.config import path

CFG = RULES["eras"]
KEY_OF = {s["label"]: k for k, s in ARCH.items()}


def tracks() -> dict[str, list[str]]:
    """Track name -> labels on that track (offense, defense, one per hybrid label)."""
    out = {}
    for group, spec in RULES["label_groups"].items():
        labels = [ARCH[a]["label"] for tier in spec["tiers"] for a in tier]
        if spec["keep"] == "one":
            out[group] = labels
        else:
            out.update({f"{group}: {lab}": [lab] for lab in labels})
    return out


def season_year(season: str) -> int:
    return int(season[:4])


def fmt(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"


def runs(seq: list[tuple[int, str | None]]) -> list[list]:
    """Run-length encode (year, label) pairs -> [label, start, end, years held].

    A run continues while the label repeats and at most `max_gap` skipped seasons lie
    between two entries."""
    out = []
    for year, lab in seq:
        if out and out[-1][0] == lab and year - out[-1][2] <= 1 + CFG["max_gap"]:
            out[-1][2] = year
            out[-1][3].append(year)
        else:
            out.append([lab, year, year, [year]])
    return out


def absorb_blips(r: list[list]) -> list[list]:
    """A one-season run between two runs of the same label is absorbed into them."""
    i = 1
    while i < len(r) - 1:
        if len(r[i][3]) == 1 and r[i - 1][0] == r[i + 1][0]:
            r[i - 1] = [r[i - 1][0], r[i - 1][1], r[i + 1][2], r[i - 1][3] + r[i + 1][3]]
            del r[i:i + 2]
            i = max(i - 1, 1)
        else:
            i += 1
    return r


def build_eras(a: pd.DataFrame) -> pd.DataFrame:
    a = a[a["qualified"].fillna(False).astype(bool) & (a["primary"] != "below_minimum")].copy()
    a["year"] = a["SEASON"].map(season_year)
    a["held"] = a["labels"].fillna("").str.split(", ")
    rows = []
    for pid, d in a.sort_values("year").groupby("PLAYER_ID"):
        name = d["PLAYER_NAME"].iloc[-1]
        for track, labels in tracks().items():
            seq = [(y, next((lab for lab in k if lab in labels), None)) for y, k in zip(d["year"], d["held"])]
            r = runs(seq)
            if CFG["absorb_blips"]:
                r = absorb_blips(r)
            for lab, start, end, years in r:
                if lab is None:
                    continue
                key = KEY_OF[lab]
                held = d[d["year"].isin(years) & d["held"].apply(lambda k, lab=lab: lab in k)]
                rows.append({"PLAYER_ID": pid, "PLAYER_NAME": name, "track": track, "label": lab,
                             "first_season": fmt(start), "last_season": fmt(end),
                             "seasons_held": len(held), "seasons_spanned": end - start + 1,
                             "avg_fit": held[f"fit_{key}"].mean(), "avg_quality": held[f"quality_{key}"].mean(),
                             "elite_seasons": int(held[f"elite_{key}"].sum())})
    return pd.DataFrame(rows).round({"avg_fit": 1, "avg_quality": 1})


def main() -> None:
    proc = path("processed")
    eras = build_eras(pd.read_parquet(proc / "player_archetypes.parquet"))
    eras = eras.sort_values(["PLAYER_NAME", "track", "first_season"]).reset_index(drop=True)
    eras.to_parquet(proc / "player_eras.parquet", index=False)
    print(f"player_eras: {len(eras):,} eras, {eras['PLAYER_ID'].nunique():,} players; "
          f"one-season eras {(eras['seasons_held'] == 1).mean():.0%}")
    print("eras per track:", eras["track"].value_counts().to_dict())


if __name__ == "__main__":
    main()
