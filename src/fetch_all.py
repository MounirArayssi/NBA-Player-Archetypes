"""Fetch every NBA.com dataset for every configured season.

    .venv/Scripts/python -m src.fetch_all                 # everything
    .venv/Scripts/python -m src.fetch_all --seasons 2018-19 2019-20
    .venv/Scripts/python -m src.fetch_all --sources general tracking

Resumable: anything already cached in data/raw/nba_api is skipped, so an
interrupted run just picks up where it stopped. Failed calls are NOT cached and
are retried on the next run. Outcomes are logged to data/raw/manifest.csv.
"""
import argparse
from collections import Counter

from tqdm import tqdm

from src.collect import (bbref_positions, defense, general, hustle, matchups, pbpstats, playoffs, playtypes,
                         shot_locations, teams, tracking)
from src.config import all_seasons

SOURCES = {
    "general": general,
    "shot_locations": shot_locations,
    "tracking": tracking,
    "defense": defense,
    "playtypes": playtypes,
    "hustle": hustle,
    "matchups": matchups,
    "teams": teams,
    "bbref": bbref_positions,  # Basketball-Reference positions (slow: >=3.5 s per page)
    "pbpstats": pbpstats,      # pbpstats.com player totals (slow: >=5 s per season)
    "playoffs": playoffs,      # playoff player + team game logs
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seasons", nargs="*", default=None, help="default: all configured seasons")
    ap.add_argument("--sources", nargs="*", default=list(SOURCES), choices=list(SOURCES))
    args = ap.parse_args()
    seasons = args.seasons or all_seasons()

    totals = Counter()
    problems = []
    jobs = [(src, s) for s in seasons for src in args.sources]
    for src, season in tqdm(jobs, desc="fetching", unit="job"):
        for key, status in SOURCES[src].fetch_season(season).items():
            totals[status] += 1
            if status in ("error", "empty"):
                problems.append((key, season, status))

    print("\nStatus counts:", dict(totals))
    if problems:
        print("\nNeeds attention (empty = cached gap, error = will retry next run):")
        for key, season, status in problems:
            print(f"  {status:6s} {key:30s} {season}")
    else:
        print("No errors or unexpected empty responses.")


if __name__ == "__main__":
    main()
