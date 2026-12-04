"""Archetype classification (rules in config/archetypes.yaml).

    .venv/Scripts/python -m src.classify     (run src.features first)
    -> data/processed/player_archetypes.parquet

For every qualified player-season:
  1. Gates    -> elig_<archetype>: passes every requirement (and the role minimum).
  2. Fit      -> fit_<archetype> (0-100): how much he plays like it, eligible or not.
  3. Labels   -> `label_groups` picks his labels from the archetypes he qualifies for: one
                 offense, one defense, any hybrids (`labels`, `n_labels`; everything he
                 qualifies for in `eligible_labels`). `primary` = that archetype, 'multiple'
                 for 2+, 'leans' / 'role_player' for none (see `leftovers`), or
                 'below_minimum' when he misses the role minimum.
  4. Quality  -> impact_pct, skill_<a>, quality_<a>, elite_<a>: how good he is at the role.

Percentiles always use qualified players of the same season (optionally within a position
group); REF thresholds are fixed values from qualified 2018-19 players.
"""
import re

import numpy as np
import pandas as pd
import yaml

from src.config import ROOT, path, settings

RULES = yaml.safe_load((ROOT / "config" / "archetypes.yaml").read_text(encoding="utf-8"))
ARCH = RULES["archetypes"]
LABEL = {a: spec["label"] for a, spec in ARCH.items()}
REF_SEASON = settings()["reference_season"]
_THRESH = re.compile(r"^P(\d+)(?:\s*\((PER|FRONT|GROUP|REF)\))?$")
_POOL = {None: "league", "PER": "perimeter", "FRONT": "frontcourt", "GROUP": "group", "REF": "league"}


def has_label(labels: pd.Series, label: str) -> pd.Series:
    """True where the comma-separated `labels` string contains `label`."""
    return labels.fillna("").str.split(", ").apply(lambda held: label in held)


# ----------------------------------------------------------------- percentiles
def pct_against(values: np.ndarray, pool: np.ndarray) -> np.ndarray:
    """Percentile (0-100) of each value within a pool; ties count half; NaN stays NaN."""
    pool = np.sort(pool[~np.isnan(pool)])
    out = np.full(len(values), np.nan)
    if len(pool) == 0:
        return out
    ok = ~np.isnan(values)
    lo = np.searchsorted(pool, values[ok], side="left")
    hi = np.searchsorted(pool, values[ok], side="right")
    out[ok] = 100.0 * (lo + 0.5 * (hi - lo)) / len(pool)
    return out


def _pools(f: pd.DataFrame, pool: str):
    """Yield (rows to score, qualified reference rows) per season for a pool:
    'league' | 'perimeter' | 'frontcourt' | 'group' (each row vs its own position group)."""
    q = f["qualified"].fillna(False).astype(bool)
    for _, idx in f.groupby("SEASON").groups.items():
        sub = f.loc[idx]
        if pool == "group":
            for grp in ("perimeter", "frontcourt"):
                rows = sub.index[sub["position_group"] == grp]
                yield rows, rows[q.loc[rows].to_numpy()]
        else:
            ref = q.loc[idx] if pool == "league" else q.loc[idx] & (sub["position_group"] == pool)
            yield idx, idx[ref.to_numpy()]


def pct_in_pool(f: pd.DataFrame, metric: str, pool: str, values: pd.Series | None = None) -> pd.Series:
    """Percentile of `metric` for every row vs qualified players of the same season.
    values: rank these per-row values instead of the row's own metric (e.g. a threshold)."""
    vals = f[metric] if values is None else values
    out = pd.Series(np.nan, index=f.index)
    for rows, ref in _pools(f, pool):
        out.loc[rows] = pct_against(vals.loc[rows].to_numpy(float), f.loc[ref, metric].to_numpy(float))
    return out


def threshold(f: pd.DataFrame, metric: str, spec) -> pd.Series:
    """Per-row threshold value for a gate (P85, P65 (GROUP), LG-0.02, a number ...)."""
    if isinstance(spec, (int, float)):
        return pd.Series(float(spec), index=f.index)
    spec = str(spec).strip()
    if spec.startswith("LG"):
        return f[f"lg_{metric}"] + float(spec[2:] or 0)
    m = _THRESH.match(spec)
    if not m:
        raise ValueError(f"bad threshold {spec!r}")
    p, scope = float(m.group(1)) / 100, m.group(2)
    if scope == "REF":   # fixed value from the reference season
        ref = f.loc[f["qualified"] & (f["SEASON"] == REF_SEASON), metric].dropna()
        return pd.Series(np.nanquantile(ref, p), index=f.index)
    out = pd.Series(np.nan, index=f.index)
    for rows, ref in _pools(f, _POOL[scope]):
        vals = f.loc[ref, metric].dropna()
        if len(vals):
            out.loc[rows] = np.nanquantile(vals, p)
    return out


# ----------------------------------------------------------------- gates
def eval_gate(f: pd.DataFrame, g: dict) -> pd.Series:
    """True where the row passes the gate (missing data fails)."""
    if "group" in g:
        return f["position_group"] == g["group"]
    if "any" in g:
        return pd.concat([eval_gate(f, x) for x in g["any"]], axis=1).any(axis=1)
    if "all" in g:
        return pd.concat([eval_gate(f, x) for x in g["all"]], axis=1).all(axis=1)
    if "at_least" in g:
        return pd.concat([eval_gate(f, x) for x in g["of"]], axis=1).sum(axis=1) >= g["at_least"]
    val, thr = f[g["metric"]], threshold(f, g["metric"], g["threshold"])
    ops = {">=": val >= thr, "<=": val <= thr, ">": val > thr, "<": val < thr}
    if g["op"] not in ops:
        raise ValueError(f"bad op {g['op']!r} (use >=, <=, > or <)")
    return ops[g["op"]]   # NaN compares False


def meets_role_minimum(f: pd.DataFrame) -> pd.Series:
    """config `role_minimum`: enough games AND a real rotation role."""
    cfg = RULES["role_minimum"]
    games_ok = (f["GP"] + f["PO_GP"]) >= cfg["games_share"] * f["lg_games"]
    po_role = ((f["po_mpg"] >= cfg["mpg"]) & (f["PO_GP"] >= cfg["playoff_min_games"])).fillna(False)
    top_minutes = (f["team_min_rank"] <= cfg["team_rank"]) & (f["mpg"] >= cfg["team_rank_min_mpg"])
    starter = f["GS"] >= cfg["starts_share"] * f["lg_games"]
    return games_ok & ((f["mpg"] >= cfg["mpg"]) | po_role | top_minutes | starter)


def eligibility(f: pd.DataFrame) -> pd.DataFrame:
    """elig_<archetype>: every gate passed and the role minimum met (NA if not qualified)."""
    role_ok = meets_role_minimum(f)
    out = pd.DataFrame({f"elig_{a}": pd.concat([eval_gate(f, g) for g in spec["gates"]], axis=1).all(axis=1) & role_ok
                        for a, spec in ARCH.items()}).astype("boolean")
    out.loc[~f["qualified"]] = pd.NA
    return out


# ----------------------------------------------------------------- derived metrics
def _mean_pct(f: pd.DataFrame, metrics: list[dict], pool: str) -> pd.Series:
    """Mean percentile of {metric, dir} entries (dir: down inverts)."""
    parts = [pct_in_pool(f, m["metric"], pool) for m in metrics]
    parts = [100 - p if m.get("dir") == "down" else p for p, m in zip(parts, metrics)]
    return pd.concat(parts, axis=1).mean(axis=1)


def add_connector_profile(f: pd.DataFrame) -> pd.DataFrame:
    """Connector skill areas (config `connector_profile`): conn_<area>, conn_n_avg,
    conn_play_rank, conn_reb_rank, conn_play_group."""
    cfg = RULES["connector_profile"]
    f = f.copy()
    for area, metrics in cfg["areas"].items():
        f[f"conn_{area}"] = _mean_pct(f, metrics, "league")
    f["conn_n_avg"] = (f[[f"conn_{a}" for a in cfg["areas"]]] >= cfg["area_floor"]).sum(axis=1)
    for area, name in (("playmaking", "conn_play_rank"), ("rebounding", "conn_reb_rank")):
        f[name] = f[f"conn_{area}"].where(f["qualified"]).groupby(f["SEASON"]).rank(pct=True) * 100
    f["conn_play_group"] = _mean_pct(f, cfg["areas"]["playmaking"], "group")
    return f


def add_shooter_movement(f: pd.DataFrame) -> pd.DataFrame:
    """ps_movement (0-100): how much he shoots on the move (config `shooter_movement`)."""
    f = f.copy()
    f["ps_movement"] = _mean_pct(f, [{"metric": m} for m in RULES["shooter_movement"]], "league")
    return f


def add_defensive_impact(f: pd.DataFrame, use_plus_minus: bool = True) -> pd.DataFrame:
    """def_tracking, def_impact, def_3d and matchup_pct (all 0-100, position-group based).

    use_plus_minus=False drops DARKO / D-RAPM everywhere (def_impact = tracking, def_3d =
    matchup + tracking). The team report uses it to check that tier results don't come from
    plus-minus, which partly credits a player for his team's results.
    """
    cfg = RULES["defensive_impact"]
    f = f.copy()
    if not use_plus_minus:
        f[["ext_darko_ddpm", "ext_d_rapm"]] = np.nan
    track = pd.Series(np.nan, index=f.index)
    for grp in ("perimeter", "frontcourt"):
        rows = f["position_group"] == grp
        track[rows] = _mean_pct(f, cfg[f"tracking_{grp}"], "group")[rows]
    f["def_tracking"] = track
    pm = pd.concat([pct_in_pool(f, c, "group") for c in ("ext_darko_ddpm", "ext_d_rapm")], axis=1).mean(axis=1)
    # no plus-minus value (e.g. waived before the end-of-season DARKO snapshot) -> tracking alone
    f["def_impact"] = (cfg["plus_minus_weight"] * pm + cfg["tracking_weight"] * track).where(pm.notna(), track)
    f["def_3d"] = three_and_d_defense(f)
    # 0 when not tracked (before 2017-18), so the DS "stopper" route simply fails
    f["matchup_pct"] = pct_in_pool(f, "matchup_difficulty", "group").fillna(0)
    return f


def three_and_d_defense(f: pd.DataFrame) -> pd.Series:
    """def_3d: weighted DARKO D-DPM / matchup difficulty / def_tracking (config
    `three_and_d_defense`); missing parts are dropped and the weights rescaled."""
    cfg = RULES["three_and_d_defense"]
    w, fb = cfg["weights"], cfg["fallback_weights"]
    darko = pct_in_pool(f, "ext_darko_ddpm", "group")
    matchup = pct_in_pool(f, "matchup_difficulty", "group")
    track = f["def_tracking"]
    with_darko = (w["darko"] * darko + w["matchup"] * matchup + w["tracking"] * track).where(
        matchup.notna(), fb["darko"] * darko + fb["tracking"] * track)
    no_darko = ((w["matchup"] * matchup + w["tracking"] * track) / (w["matchup"] + w["tracking"])).where(
        matchup.notna(), track)
    return with_darko.where(darko.notna(), no_darko)


# ----------------------------------------------------------------- fit
def fit_scores(f: pd.DataFrame) -> pd.DataFrame:
    """fit_<archetype> (0-100) for every qualified row."""
    cache: dict[tuple, pd.Series] = {}

    def pct(m: dict, pool: str) -> pd.Series:
        if m.get("raw"):   # already a 0-100 score
            p = f[m["metric"]]
        else:
            key = (m["metric"], pool)
            if key not in cache:
                cache[key] = pct_in_pool(f, m["metric"], pool)
            p = cache[key]
        return 100 - p if m["dir"] == "down" else p

    def mean(metrics: list[dict], pool: str) -> pd.Series:
        return pd.concat([pct(m, pool) for m in metrics], axis=1).mean(axis=1)

    out = {}
    for a, spec in ARCH.items():
        if a == "defensive_specialist":   # centers scored as rim protectors, others as perimeter
            def styled(metrics, pool):
                m = pd.concat([pct(x, pool) for x in metrics], axis=1)
                return m.mean(axis=1).where(m.notna().sum(axis=1) >= spec["fit_min_stats"])
            out[a] = styled(spec["fit_perimeter"], "league").where(
                f["c_share"] < spec["fit_center_share"], styled(spec["fit_frontcourt"], "frontcourt"))
        elif any("half" in m for m in spec["fit"]):   # mean of the halves (e.g. shoot / defense)
            halves = dict.fromkeys(m["half"] for m in spec["fit"])
            out[a] = pd.concat([mean([m for m in spec["fit"] if m["half"] == h], spec["pool"]) for h in halves],
                               axis=1).mean(axis=1)
        else:
            out[a] = mean(spec["fit"], spec["pool"])
    res = pd.DataFrame({f"fit_{a}": s.round(1) for a, s in out.items()})
    res.loc[~f["qualified"]] = np.nan
    return res


# ----------------------------------------------------------------- quality
def quality_scores(f: pd.DataFrame, labels: pd.Series) -> pd.DataFrame:
    """impact_pct, skill_<a>, quality_<a>, elite_<a> (config `quality`)."""
    cfg = RULES["quality"]
    impact = pct_in_pool(f, cfg["impact_metric"], "league")
    out = {"impact_pct": impact}
    for a, metrics in cfg["skill"].items():
        skill = _mean_pct(f, metrics, "league")
        quality = cfg["impact_weight"] * impact + cfg["skill_weight"] * skill   # NaN without DARKO
        holds = has_label(labels, LABEL[a])
        cut = quality[holds].quantile(1 - cfg["elite_top"])                     # all seasons pooled
        out[f"skill_{a}"], out[f"quality_{a}"], out[f"elite_{a}"] = skill, quality, holds & (quality >= cut)
    res = pd.DataFrame(out, index=f.index)
    num = [c for c in res.columns if not c.startswith("elite_")]
    res[num] = res[num].round(1)
    res.loc[~f["qualified"].fillna(False).astype(bool), num] = np.nan
    return res


# ----------------------------------------------------------------- leftovers
def gate_gap(f: pd.DataFrame, g: dict) -> pd.Series:
    """How far each row is from passing a gate, in percentile points (0 = passes).

    The player's percentile is compared with the threshold's percentile in the same pool,
    so P-thresholds, fixed numbers and league-relative values are all measured alike.
    inf = can't get there (wrong position group or missing data).
    """
    if "group" in g:
        return pd.Series(np.where(f["position_group"] == g["group"], 0.0, np.inf), index=f.index)
    if "any" in g:
        return pd.concat([gate_gap(f, x) for x in g["any"]], axis=1).min(axis=1)
    if "all" in g:
        return pd.concat([gate_gap(f, x) for x in g["all"]], axis=1).max(axis=1)
    if "at_least" in g:
        gaps = np.sort(pd.concat([gate_gap(f, x) for x in g["of"]], axis=1).to_numpy(), axis=1)
        return pd.Series(gaps[:, g["at_least"] - 1], index=f.index)
    m = _THRESH.match(str(g["threshold"]).strip())
    pool = _POOL[m.group(2)] if m else "league"
    p_val = pct_in_pool(f, g["metric"], pool)
    p_thr = pct_in_pool(f, g["metric"], pool, values=threshold(f, g["metric"], g["threshold"]))
    short = (p_thr - p_val) if g["op"] in (">=", ">") else (p_val - p_thr)
    gap = short.clip(lower=0.1)                         # a failed gate is always > 0
    return gap.where(~eval_gate(f, g), 0.0).fillna(np.inf)


def leftovers(f: pd.DataFrame, fit: pd.DataFrame, open_rows: pd.Series) -> pd.DataFrame:
    """For players with no archetype (open_rows): `leans` and `plays_like` (' / ' lists)."""
    cfg = RULES["leftovers"]
    leans = {i: [] for i in f.index[open_rows]}
    plays = {i: [] for i in f.index[open_rows]}
    for a, spec in ARCH.items():
        gates = spec["gates"]
        gaps = pd.concat([gate_gap(f, g) for g in gates], axis=1)
        lean = open_rows & ((gaps > 0).sum(axis=1) == 1) & (gaps.max(axis=1) <= cfg["lean_max_gap"])
        pos = [k for k, g in enumerate(gates)   # position requirements must be met for plays_like
               if any("group" in x or x.get("metric") in cfg["position_metrics"] for x in g.get("any", [g]))]
        pos_ok = (gaps.iloc[:, pos] == 0).all(axis=1) if pos else True
        like = open_rows & ~lean & pos_ok & (fit[f"fit_{a}"] >= cfg["plays_like_fit"])
        for i in f.index[lean]:
            leans[i].append(spec["label"])
        for i in f.index[like]:
            plays[i].append(spec["label"])
    out = pd.DataFrame(index=f.index, columns=["leans", "plays_like"], dtype=object)
    for i in leans:
        out.at[i, "leans"] = " / ".join(leans[i]) or pd.NA
        out.at[i, "plays_like"] = " / ".join(plays[i]) if not leans[i] and plays[i] else pd.NA
    return out


# ----------------------------------------------------------------- labels
def group_labels(elig: pd.DataFrame, fit: pd.DataFrame) -> pd.Series:
    """List of archetype keys each player is labelled with (config `label_groups`)."""
    held = elig.fillna(False).astype(bool)
    out = pd.Series([[] for _ in elig.index], index=elig.index, dtype=object)
    for i in elig.index:
        labels = []
        for grp in RULES["label_groups"].values():
            for tier in grp["tiers"]:
                have = [a for a in tier if held.at[i, f"elig_{a}"]]
                if have:
                    if grp["keep"] == "one":   # highest fit wins inside the tier
                        have = [max(have, key=lambda a: np.nan_to_num(fit.at[i, f"fit_{a}"], nan=-1))]
                    labels += have
                    break
        out.at[i] = labels
    return out


def build_archetypes(f: pd.DataFrame, use_plus_minus: bool = True) -> pd.DataFrame:
    """Full classification of player_features rows -> the player_archetypes table."""
    f = add_shooter_movement(add_connector_profile(add_defensive_impact(f, use_plus_minus)))
    elig = eligibility(f)
    fit = fit_scores(f)
    keys = group_labels(elig, fit)
    held = elig.fillna(False).astype(bool)

    res = pd.DataFrame(index=f.index)
    res["eligible_labels"] = held.apply(lambda r: ", ".join(LABEL[c[5:]] for c in held.columns if r[c]), axis=1)
    res["labels"] = keys.apply(lambda k: ", ".join(LABEL[a] for a in k))
    res["n_labels"] = keys.str.len()
    qualified = f["qualified"].fillna(False).astype(bool)
    open_rows = qualified & meets_role_minimum(f) & (res["n_labels"] == 0)
    res = res.join(leftovers(f, fit, open_rows))

    # primary: the archetype / 'multiple' / 'leans' / 'role_player' / 'below_minimum'
    res["primary"] = pd.Series(pd.NA, index=f.index, dtype=object)
    res.loc[res["n_labels"] == 1, "primary"] = keys[res["n_labels"] == 1].str[0]
    res.loc[res["n_labels"] >= 2, "primary"] = "multiple"
    res.loc[open_rows, "primary"] = np.where(res.loc[open_rows, "leans"].notna(), "leans", "role_player")
    res.loc[qualified & ~meets_role_minimum(f), "primary"] = "below_minimum"
    res["primary_label"] = res["primary"].map(LABEL | {"multiple": "Multiple", "role_player": "Role Player",
                                                       "below_minimum": "Below minimum"})
    res.loc[res["primary"] == "leans", "primary_label"] = "Leans " + res["leans"]

    keep = ["PLAYER_ID", "SEASON", "PLAYER_NAME", "teams", "MIN", "GP", "GS", "mpg", "team_min_rank", "PO_GP",
            "po_mpg", "qualified", "position_group", "def_tracking", "def_impact", "def_3d",
            "conn_n_avg", "conn_play_rank", "conn_reb_rank", "ps_movement"]
    qual = quality_scores(f, res["labels"])
    out = pd.concat([f[keep], elig, fit, res, qual], axis=1)
    out["n_elite"] = qual.filter(like="elite_").sum(axis=1)
    return out


def main() -> None:
    proc = path("processed")
    out = build_archetypes(pd.read_parquet(proc / "player_features.parquet"))
    out.to_parquet(proc / "player_archetypes.parquet", index=False)
    q = out[out["qualified"]]
    share = lambda p: f"{(q['primary'] == p).mean():.0%}"   # noqa: E731
    print(f"player_archetypes: {len(out):,} rows; qualified {len(q):,}; 2+ labels {(q['n_labels'] >= 2).mean():.0%}; "
          f"leans {share('leans')}; role player {share('role_player')}; below minimum {share('below_minimum')}")


if __name__ == "__main__":
    main()
