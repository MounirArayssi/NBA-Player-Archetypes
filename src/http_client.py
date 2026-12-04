"""Polite, retrying wrapper around nba_api endpoint classes.

stats.nba.com throttles aggressively and sometimes just hangs, so every call:
  * waits at least `min_delay_seconds` (+ random jitter) since the previous call,
  * sends browser-like headers,
  * uses a long timeout,
  * retries with exponential backoff (2s, 4s, 8s, ...) on any error.
"""
import inspect
import random
import time

from nba_api.stats import endpoints as nba_endpoints

from src.config import settings

from nba_api.stats.library.http import NBAStatsHTTP

# Browser-like headers. We reuse nba_api's maintained set: stats.nba.com silently
# drops (times out) requests whose headers it dislikes, and a hand-written set
# (extra Origin, missing Sec-* headers) failed in testing while this one works.
HEADERS = dict(NBAStatsHTTP.headers)

_last_call = 0.0


def _throttle() -> None:
    """Sleep so consecutive requests are at least min_delay (+ jitter) apart."""
    global _last_call
    cfg = settings()["requests"]["nba"]
    gap = cfg["min_delay_seconds"] + random.uniform(0, cfg["jitter_seconds"])
    wait = _last_call + gap - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_call = time.monotonic()


def _season_type_kwarg(endpoint_cls) -> str:
    """Endpoints disagree on the season-type parameter name; pick the right one."""
    sig = inspect.signature(endpoint_cls.__init__).parameters
    for name in ("season_type_all_star", "season_type_playoffs"):
        if name in sig:
            return name
    raise ValueError(f"{endpoint_cls.__name__} has no season-type parameter")


def call_endpoint(endpoint_name: str, season: str, params: dict, season_type: str | None = None) -> dict:
    """Call an nba_api endpoint by class name and return its raw JSON dict.

    season_type defaults to settings.season_type ('Regular Season'); playoff
    datasets pass 'Playoffs'. Raises the last exception if all retries fail.
    """
    cfg = settings()["requests"]["nba"]
    module = getattr(nba_endpoints, endpoint_name.lower())
    cls = getattr(module, endpoint_name)
    kwargs = dict(params)
    kwargs["season"] = season
    kwargs[_season_type_kwarg(cls)] = season_type or settings()["season_type"]

    last_err = None
    for attempt in range(cfg["max_retries"]):
        _throttle()
        try:
            resp = cls(**kwargs, headers=HEADERS, timeout=cfg["timeout_seconds"])
            return resp.get_dict()
        except Exception as e:  # noqa: BLE001 - network/JSON errors all retried
            last_err = e
            backoff = cfg["backoff_base_seconds"] * (2 ** attempt)
            print(f"  ! {endpoint_name} {season} attempt {attempt + 1} failed "
                  f"({type(e).__name__}); retrying in {backoff}s")
            time.sleep(backoff)
    raise last_err
