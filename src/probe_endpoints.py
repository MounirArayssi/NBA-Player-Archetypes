"""Phase 1.1 endpoint probe.

Makes one live call per (dataset, season) for a small set of seasons to confirm
that each nba_api endpoint returns data, which columns it returns, and which
season each dataset starts in. Writes results to reports/endpoint_probe.json.

This is a one-off verification tool, not the production collector. Raw probe
responses are saved under data/raw/_probe/ so re-running skips finished calls.

Run:  .venv/Scripts/python -m src.probe_endpoints
"""
import json
import time
from pathlib import Path

from nba_api.stats.endpoints import (
    leaguedashplayerstats,
    leaguedashplayershotlocations,
    leaguedashptstats,
    leaguedashptdefend,
    synergyplaytypes,
    leaguehustlestatsplayer,
    matchupsrollup,
    leagueseasonmatchups,
)

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "raw" / "_probe"
OUT = ROOT / "reports" / "endpoint_probe.json"
DELAY = 1.5
TIMEOUT = 60
RS = "Regular Season"

CORE_SEASONS = ["2013-14", "2018-19", "2025-26"]
EARLY_SEASONS = ["2013-14", "2014-15", "2015-16", "2016-17", "2017-18", "2018-19", "2025-26"]
GOBERT = "203497"  # used to keep matchup probes small


def probes():
    """Yield (name, season, callable) for every probe call."""
    for s in CORE_SEASONS:
        for mt in ["Base", "Advanced", "Scoring", "Usage", "Misc"]:
            yield f"dash_{mt}", s, lambda s=s, mt=mt: leaguedashplayerstats.LeagueDashPlayerStats(
                season=s, season_type_all_star=RS, measure_type_detailed_defense=mt,
                per_mode_detailed="Per100Possessions", timeout=TIMEOUT)
        yield "shot_locations_zone", s, lambda s=s: leaguedashplayershotlocations.LeagueDashPlayerShotLocations(
            season=s, season_type_all_star=RS, distance_range="By Zone",
            per_mode_detailed="Totals", timeout=TIMEOUT)
        for pt in ["Possessions", "Passing", "Drives", "CatchShoot", "PullUpShot", "Defense"]:
            yield f"pt_{pt}", s, lambda s=s, pt=pt: leaguedashptstats.LeagueDashPtStats(
                season=s, season_type_all_star=RS, pt_measure_type=pt,
                player_or_team="Player", per_mode_simple="Totals", timeout=TIMEOUT)
        yield "ptdefend_lt6ft", s, lambda s=s: leaguedashptdefend.LeagueDashPtDefend(
            season=s, season_type_all_star=RS, defense_category="Less Than 6Ft",
            per_mode_simple="Totals", timeout=TIMEOUT)
    for s in EARLY_SEASONS:
        yield "synergy_Isolation", s, lambda s=s: synergyplaytypes.SynergyPlayTypes(
            season=s, season_type_all_star=RS, play_type_nullable="Isolation",
            type_grouping_nullable="offensive", player_or_team_abbreviation="P",
            per_mode_simple="Totals", timeout=TIMEOUT)
        yield "hustle", s, lambda s=s: leaguehustlestatsplayer.LeagueHustleStatsPlayer(
            season=s, season_type_all_star=RS, per_mode_time="Totals", timeout=TIMEOUT)
        yield "matchupsrollup_def_gobert", s, lambda s=s: matchupsrollup.MatchupsRollup(
            season=s, season_type_playoffs=RS, def_player_id_nullable=GOBERT,
            per_mode_simple="Totals", timeout=TIMEOUT)
    for s in ["2018-19", "2025-26"]:
        for pt in ["PRBallHandler", "PRRollman", "Spotup", "OffScreen", "Handoff", "Postup", "Cut", "Transition"]:
            yield f"synergy_{pt}", s, lambda s=s, pt=pt: synergyplaytypes.SynergyPlayTypes(
                season=s, season_type_all_star=RS, play_type_nullable=pt,
                type_grouping_nullable="offensive", player_or_team_abbreviation="P",
                per_mode_simple="Totals", timeout=TIMEOUT)
        yield "seasonmatchups_def_gobert", s, lambda s=s: leagueseasonmatchups.LeagueSeasonMatchups(
            season=s, season_type_playoffs=RS, def_player_id_nullable=GOBERT,
            per_mode_simple="Totals", timeout=TIMEOUT)
    # Full-league matchup rollup (no player filter): checks size/feasibility.
    yield "matchupsrollup_all", "2018-19", lambda: matchupsrollup.MatchupsRollup(
        season="2018-19", season_type_playoffs=RS, per_mode_simple="Totals", timeout=TIMEOUT)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    results = []
    for name, season, fn in probes():
        f = CACHE / f"{name}__{season}.json"
        if f.exists():
            raw = json.loads(f.read_text())
        else:
            raw = None
            for attempt in range(3):
                try:
                    raw = fn().get_dict()
                    break
                except Exception as e:  # noqa: BLE001 - probe records any failure
                    err = f"{type(e).__name__}: {e}"[:200]
                    time.sleep(DELAY * (2 ** (attempt + 1)))
            time.sleep(DELAY)
            if raw is None:
                results.append({"dataset": name, "season": season, "status": "error", "error": err})
                print(f"ERROR  {name:30s} {season}  {err}")
                continue
            f.write_text(json.dumps(raw))
        sets = raw.get("resultSets") or raw.get("resultSet") or []
        if isinstance(sets, dict):
            sets = [sets]
        first = sets[0] if sets else {}
        headers = first.get("headers", [])
        # Some endpoints return multi-row headers (column groups) -> take last row.
        if headers and isinstance(headers[0], dict):
            headers = headers[-1].get("columnNames", headers)
        rows = first.get("rowSet", [])
        status = "ok" if rows else "empty"
        results.append({"dataset": name, "season": season, "status": status,
                        "rows": len(rows), "columns": headers})
        print(f"{status.upper():6s} {name:30s} {season}  rows={len(rows)}")
    OUT.write_text(json.dumps(results, indent=1))
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
