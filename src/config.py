"""Load project settings and the verified endpoint registry from config/."""
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


@lru_cache
def settings() -> dict:
    return yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))


@lru_cache
def endpoints() -> dict:
    return yaml.safe_load((ROOT / "config" / "endpoints.yaml").read_text(encoding="utf-8"))["datasets"]


@lru_cache
def external_apis() -> dict:
    return yaml.safe_load((ROOT / "config" / "endpoints.yaml").read_text(encoding="utf-8"))["external_apis"]


def season_start_year(season: str) -> int:
    """'2018-19' -> 2018"""
    return int(season[:4])


def all_seasons() -> list[str]:
    """Every season from settings.seasons.first to .last, as 'YYYY-YY' strings."""
    s = settings()["seasons"]
    first, last = season_start_year(s["first"]), season_start_year(s["last"])
    return [f"{y}-{str(y + 1)[-2:]}" for y in range(first, last + 1)]


def dataset_available(dataset: str, season: str) -> bool:
    """True if the season is on/after the dataset's verified first season."""
    first = endpoints()[dataset]["first_season"]
    return season_start_year(season) >= season_start_year(first)


def path(key: str) -> Path:
    """Resolve a settings.paths entry to an absolute path."""
    return ROOT / settings()["paths"][key]
