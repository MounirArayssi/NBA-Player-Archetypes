"""Shared fetch + parse helpers used by every NBA.com collector module.

fetch()  : cache-first download of one (dataset, season, variant) using the
           parameters in config/endpoints.yaml; records the outcome in the manifest.
to_df()  : turn a raw NBA.com JSON response into a DataFrame (handles the
           two-level headers used by shot-location endpoints).
"""
import pandas as pd

from src import cache
from src.config import dataset_available, endpoints
from src.http_client import call_endpoint


def fetch(dataset: str, season: str, variant: str = "", extra_params: dict | None = None) -> str:
    """Make sure the raw response for (dataset, season, variant) is on disk.

    Returns the status: 'cached' | 'ok' | 'empty' | 'not_available' | 'error'.
    Never re-downloads something already cached (including cached-empty responses).
    """
    if not dataset_available(dataset, season):
        cache.record(dataset, season, variant, "not_available")
        return "not_available"
    if cache.raw_path(dataset, season, variant).exists():
        return "cached"

    spec = endpoints()[dataset]
    params = {**spec.get("params", {}), **(extra_params or {})}
    try:
        raw = call_endpoint(spec["endpoint"], season, params, season_type=spec.get("season_type"))
    except Exception as e:  # noqa: BLE001
        cache.record(dataset, season, variant, "error", error=f"{type(e).__name__}: {e}")
        return "error"

    cache.save_raw(dataset, season, variant, raw)
    n = len(to_df(raw))
    status = "ok" if n else "empty"
    cache.record(dataset, season, variant, status, rows=n)
    return status


def _first_result_set(raw: dict) -> dict:
    rs = raw.get("resultSets", raw.get("resultSet"))
    return rs[0] if isinstance(rs, list) else rs


def to_df(raw: dict) -> pd.DataFrame:
    """Raw JSON -> DataFrame. Two-level headers become 'GROUP__COL' names."""
    rs = _first_result_set(raw)
    headers = rs["headers"]
    if headers and isinstance(headers[0], dict):  # e.g. shot locations by zone
        groups, cols = headers[0], headers[-1]["columnNames"]
        skip, span = groups["columnsToSkip"], groups["columnSpan"]
        names = list(cols[:skip])
        for i, col in enumerate(cols[skip:]):
            names.append(f"{groups['columnNames'][i // span]}__{col}")
        return pd.DataFrame(rs["rowSet"], columns=names)
    return pd.DataFrame(rs["rowSet"], columns=headers)


def load(dataset: str, season: str, variant: str = "") -> pd.DataFrame | None:
    """Cached raw -> DataFrame, or None if not fetched / not available."""
    raw = cache.load_raw(dataset, season, variant)
    return None if raw is None else to_df(raw)


def drop_rank_cols(df: pd.DataFrame) -> pd.DataFrame:
    return df.loc[:, [c for c in df.columns if not c.endswith("_RANK")]]


# Identifier columns every player table shares; collectors drop these before
# prefixing so the merge has a single copy (taken from the base table).
ID_COLS = ["PLAYER_NAME", "NICKNAME", "TEAM_ID", "TEAM_ABBREVIATION", "AGE", "W", "L", "W_PCT", "TEAM_COUNT"]


def prefixed(df: pd.DataFrame, prefix: str, keep: list[str] | None = None) -> pd.DataFrame:
    """Keep PLAYER_ID (+ optional subset), drop shared id columns, prefix the rest."""
    df = drop_rank_cols(df)
    cols = keep if keep is not None else [c for c in df.columns if c not in ID_COLS and c != "PLAYER_ID"]
    out = df[["PLAYER_ID"] + cols].copy()
    return out.rename(columns={c: f"{prefix}{c}" for c in cols})
