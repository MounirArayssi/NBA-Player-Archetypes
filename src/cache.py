"""Disk cache for raw API responses + a manifest recording what was fetched.

Layout:   data/raw/nba_api/<dataset>/<season>[__<variant>].json
Manifest: data/raw/manifest.csv  (one row per dataset/season/variant, latest status wins)

Status values:
  ok             - response cached, has rows
  empty          - response cached, zero rows (a real coverage gap; not re-fetched)
  not_available  - season is before the dataset's verified first season (no call made)
  error          - all retries failed (NOT cached, so the next run tries again)
"""
import csv
import json
from datetime import datetime
from pathlib import Path

from src.config import ROOT, path

MANIFEST = ROOT / "data" / "raw" / "manifest.csv"
FIELDS = ["dataset", "season", "variant", "status", "rows", "fetched_at", "error"]


def raw_path(dataset: str, season: str, variant: str = "") -> Path:
    name = season + (f"__{variant}" if variant else "") + ".json"
    return path("raw_nba") / dataset / name


def load_raw(dataset: str, season: str, variant: str = "") -> dict | None:
    p = raw_path(dataset, season, variant)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def save_raw(dataset: str, season: str, variant: str, raw: dict) -> None:
    p = raw_path(dataset, season, variant)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(raw), encoding="utf-8")
    tmp.replace(p)  # atomic: an interrupted run never leaves a half-written file


def record(dataset: str, season: str, variant: str, status: str, rows: int = 0, error: str = "") -> None:
    """Append a manifest row (readers keep the latest row per key)."""
    new = not MANIFEST.exists()
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"dataset": dataset, "season": season, "variant": variant, "status": status,
                    "rows": rows, "fetched_at": datetime.now().isoformat(timespec="seconds"),
                    "error": error[:300]})


def read_manifest():
    """Manifest as a DataFrame, deduplicated to the latest status per key."""
    import pandas as pd

    if not MANIFEST.exists():
        return pd.DataFrame(columns=FIELDS)
    m = pd.read_csv(MANIFEST, dtype={"variant": str}, keep_default_na=False)
    return m.drop_duplicates(["dataset", "season", "variant"], keep="last").reset_index(drop=True)
