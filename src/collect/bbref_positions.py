"""Basketball-Reference play-by-play position estimates (% of minutes at PG..C).

Source page: https://www.basketball-reference.com/leagues/NBA_<end_year>_play-by-play.html
  table#pbp_stats -> one season-total row per player (traded players are tagged
  '2TM'/'3TM'; older pages used 'TOT'), followed by per-team rows with
  class="partial_table", which we skip.

Politeness: one request every >= 3.5 s (settings.requests.bbref), HTML cached in
data/raw/bbref/ so each page is downloaded exactly once.

Matching to NBA.com PLAYER_IDs, per season, in this order:
  1. config/name_overrides.csv     (manual: bbref_id -> nba_player_id; always wins)
  2. exact normalized name          (accents stripped, punctuation + Jr./Sr./II/III removed)
  3. same last name + same games played (catches nicknames, e.g. 'Moe' vs 'Maurice')
Anything left is written to reports/unmatched_bbref.csv for manual fixing.
"""
import re
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup
from unidecode import unidecode

from src import cache
from src.config import ROOT, path, season_start_year, settings

OVERRIDES = ROOT / "config" / "name_overrides.csv"
UNMATCHED = ROOT / "reports" / "unmatched_bbref.csv"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}
POS_COLS = {"pct_1": "PG_PCT", "pct_2": "SG_PCT", "pct_3": "SF_PCT", "pct_4": "PF_PCT", "pct_5": "C_PCT"}
_last_call = 0.0


# ---------------------------------------------------------------- fetch
def page_path(season: str) -> Path:
    return path("raw_bbref") / f"NBA_{season_start_year(season) + 1}_play-by-play.html"


def fetch_season(season: str) -> dict:
    """Download + cache one season page (skips if cached). Returns {key: status}."""
    global _last_call
    key = "bbref_positions"
    p = page_path(season)
    if p.exists():
        return {key: "cached"}
    cfg = settings()["requests"]["bbref"]
    url = f"https://www.basketball-reference.com/leagues/{p.name}"
    err = ""
    for attempt in range(cfg["max_retries"]):
        wait = _last_call + cfg["min_delay_seconds"] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            r = requests.get(url, headers=HEADERS, timeout=cfg["timeout_seconds"])
            if r.status_code == 429:  # rate limited: BBRef asks for a long pause
                err = "HTTP 429"
                time.sleep(60 * (attempt + 1))
                continue
            r.raise_for_status()
            p.parent.mkdir(parents=True, exist_ok=True)
            # Save raw bytes: BBRef pages are UTF-8 but the HTTP header doesn't say so,
            # and requests' r.text would fall back to Latin-1 and garble 'Jokić'.
            p.write_bytes(r.content)
            n = len(parse_season(season))
            cache.record(key, season, "", "ok" if n else "empty", rows=n)
            return {key: "ok" if n else "empty"}
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
            time.sleep(cfg["min_delay_seconds"] * (2 ** attempt))
    cache.record(key, season, "", "error", error=err)
    return {key: "error"}


# ---------------------------------------------------------------- parse
def parse_season(season: str) -> pd.DataFrame:
    """Season-total rows only: bbref_id, name, team, pos, G, MP, PG_PCT..C_PCT (0-100)."""
    soup = BeautifulSoup(page_path(season).read_text(encoding="utf-8"), "lxml")
    table = soup.find("table", id="pbp_stats")
    rows = []
    for tr in table.find("tbody").find_all("tr"):
        classes = tr.get("class") or []
        if "partial_table" in classes or "thead" in classes:
            continue
        cells = {c.get("data-stat"): c for c in tr.find_all(["th", "td"])}
        name_cell = cells.get("name_display")
        if name_cell is None or not name_cell.get("data-append-csv"):
            continue  # e.g. 'League Average' row
        rec = {
            "bbref_id": name_cell["data-append-csv"],
            "bbref_name": name_cell.get_text(strip=True),
            "bbref_team": cells["team_name_abbr"].get_text(strip=True),
            "bbref_pos": cells["pos"].get_text(strip=True),
            "bbref_G": _num(cells["games"]),
            "bbref_MP": _num(cells["mp"]),
        }
        for stat, col in POS_COLS.items():
            rec[col] = _num(cells.get(stat))
        rows.append(rec)
    df = pd.DataFrame(rows)
    df["SEASON"] = season
    # Players with no minutes at all have blank percentages; a real 0% is '0'.
    return df


def _num(cell):
    if cell is None:
        return None
    t = cell.get_text(strip=True).replace("%", "").replace(",", "")
    return float(t) if t else None


# ---------------------------------------------------------------- match
_SUFFIX = re.compile(r"\s(jr|sr|ii|iii|iv|v)$")  # only a trailing suffix ('JR Smith' keeps 'jr')


def normalize(name: str) -> str:
    """'Nikola Jokić' -> 'nikola jokic'; 'Gary Payton II' -> 'gary payton';
    'J.R. Smith' and 'JR Smith' -> 'jr smith'."""
    s = unidecode(str(name)).lower()
    s = re.sub(r"[.'`]", "", s)       # J.R. -> jr, O'Brien -> obrien
    s = re.sub(r"[\-,]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return _SUFFIX.sub("", s)


def _last(name: str) -> str:
    parts = normalize(name).split()
    return parts[-1] if parts else ""


def load_overrides() -> pd.DataFrame:
    if not OVERRIDES.exists():
        return pd.DataFrame(columns=["bbref_id", "nba_player_id", "note"])
    return pd.read_csv(OVERRIDES, dtype={"bbref_id": str}, comment="#")


def match_season(season: str, nba_players: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Attach PLAYER_ID to the BBRef rows for one season.

    nba_players: PLAYER_ID, PLAYER_NAME, GP for that season (from base_totals).
    Returns (matched rows with PLAYER_ID + match_method, unmatched rows from either side).
    """
    bb = parse_season(season).copy()
    nba = nba_players[["PLAYER_ID", "PLAYER_NAME", "GP"]].copy()
    nba["norm"] = nba["PLAYER_NAME"].map(normalize)
    nba["last"] = nba["PLAYER_NAME"].map(_last)
    bb["norm"] = bb["bbref_name"].map(normalize)
    bb["last"] = bb["bbref_name"].map(_last)
    bb["PLAYER_ID"] = pd.NA
    bb["match_method"] = pd.NA

    # 1. manual overrides
    ov = load_overrides()
    ov_map = dict(zip(ov["bbref_id"], ov["nba_player_id"]))
    hit = bb["bbref_id"].isin(ov_map)
    bb.loc[hit, "PLAYER_ID"] = bb.loc[hit, "bbref_id"].map(ov_map)
    bb.loc[hit, "match_method"] = "override"

    # 2. exact normalized name (only when the name is unique on the NBA side)
    unique_norm = nba.drop_duplicates("norm", keep=False).set_index("norm")["PLAYER_ID"]
    todo = bb["PLAYER_ID"].isna() & bb["norm"].isin(unique_norm.index)
    bb.loc[todo, "PLAYER_ID"] = bb.loc[todo, "norm"].map(unique_norm)
    bb.loc[todo, "match_method"] = "name"

    # 3. last name + games played, among NBA players not yet taken
    taken = set(bb["PLAYER_ID"].dropna())
    pool = nba[~nba["PLAYER_ID"].isin(taken)]
    for i in bb.index[bb["PLAYER_ID"].isna()]:
        cand = pool[(pool["last"] == bb.at[i, "last"]) & (pool["GP"] == bb.at[i, "bbref_G"])]
        if len(cand) == 1:
            bb.at[i, "PLAYER_ID"] = cand["PLAYER_ID"].iat[0]
            bb.at[i, "match_method"] = "last_name+games"
            pool = pool[pool["PLAYER_ID"] != cand["PLAYER_ID"].iat[0]]

    matched = bb[bb["PLAYER_ID"].notna()].drop(columns=["norm", "last"])
    matched["PLAYER_ID"] = matched["PLAYER_ID"].astype("int64")

    un_bb = bb[bb["PLAYER_ID"].isna()].assign(side="bbref_only")[
        ["SEASON", "side", "bbref_id", "bbref_name", "bbref_team", "bbref_G", "bbref_MP"]]
    un_nba = nba[~nba["PLAYER_ID"].isin(set(matched["PLAYER_ID"]))].assign(side="nba_only", SEASON=season)[
        ["SEASON", "side", "PLAYER_ID", "PLAYER_NAME", "GP"]]
    unmatched = pd.concat([un_bb, un_nba], ignore_index=True)
    return matched, unmatched


def build_all(seasons: list[str], nba_by_season: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Match every season, write reports/unmatched_bbref.csv, return matched rows."""
    matched, unmatched = [], []
    for s in seasons:
        if not page_path(s).exists():
            continue
        m, u = match_season(s, nba_by_season[s])
        if m["PLAYER_ID"].duplicated().any():
            dups = m[m["PLAYER_ID"].duplicated(keep=False)]
            raise ValueError(f"{s}: several BBRef rows matched one NBA player:\n{dups}")
        matched.append(m)
        unmatched.append(u)
    UNMATCHED.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(unmatched, ignore_index=True).to_csv(UNMATCHED, index=False)
    return pd.concat(matched, ignore_index=True)
