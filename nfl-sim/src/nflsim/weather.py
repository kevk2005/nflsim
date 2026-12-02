"""Milestone 5 item 4: weather FORECASTS for upcoming games only (Open-Meteo).

What this is:
  - A forecast for kickoff hour at the venue, pulled from the Open-Meteo
    forecast API (free, no key) for games that have not started yet.
  - Every pull is saved with its UTC pull time (data/raw/weather/), and
    data/processed/weather_forecasts.parquet keeps the latest pre-kickoff
    forecast per game.
  - Display only (game report, app). It is NOT a model input.

What this is not:
  - No historical weather. Game-time actual conditions (nflverse temp/wind, or
    reanalysis archives) are never fetched or used, and no historical forecasts
    are used, so weather cannot be walk-forward tested. In backtests weather is
    "unavailable" (features.assemble_game_features). Because it cannot pass the
    Milestone 5 keep test, it never changes a simulation.

Indoor games: roof "dome"/"closed" are reported as indoor with no forecast.
Retractable roofs ("open"/"retractable" in the schedule) are fetched and
flagged, since the roof may be closed on game day.

Usage:  python -m nflsim.weather [--days 7] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import pandas as pd

from .ingest import PROCESSED, RAW
from .travel import VENUES

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
RAW_DIR = RAW / "weather"
LATEST = PROCESSED / "weather_forecasts.parquet"
HOURLY = "temperature_2m,precipitation_probability,precipitation,wind_speed_10m,wind_gusts_10m"
NOTE = ("Forecast only (Open-Meteo), info only: not a model input. Weather is unavailable in "
        "backtests (no historical forecasts are used; game-time actuals are never used).")

try:
    import certifi as _certifi
    _SSL = ssl.create_default_context(cafile=_certifi.where())
except ImportError:   # pragma: no cover
    _SSL = None


def kickoff_utc(gameday, gametime) -> pd.Timestamp | None:
    """nflverse gameday + gametime (US Eastern, 24h 'HH:MM') -> UTC timestamp."""
    if not isinstance(gametime, str) or ":" not in gametime:
        return None
    t = pd.Timestamp(f"{pd.Timestamp(gameday):%Y-%m-%d} {gametime}")
    return t.tz_localize("America/New_York").tz_convert("UTC")


def upcoming(games: pd.DataFrame, now: pd.Timestamp, days: int) -> pd.DataFrame:
    g = games.copy()
    g["kickoff_utc"] = [kickoff_utc(d, t) for d, t in zip(g["gameday"], g["gametime"])]
    g = g.dropna(subset=["kickoff_utc"])
    return g[(g["kickoff_utc"] > now) & (g["kickoff_utc"] <= now + pd.Timedelta(days=days))]


def _fetch(lat: float, lon: float) -> dict:
    q = urllib.parse.urlencode({"latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}",
                                "hourly": HOURLY, "temperature_unit": "fahrenheit",
                                "wind_speed_unit": "mph", "precipitation_unit": "inch",
                                "timezone": "UTC", "forecast_days": 16})
    with urllib.request.urlopen(f"{FORECAST_URL}?{q}", timeout=30, context=_SSL) as r:
        return json.loads(r.read())


def forecast_rows(games: pd.DataFrame, now: pd.Timestamp | None = None, days: int = 7,
                  fetch=_fetch) -> pd.DataFrame:
    """One row per upcoming game: kickoff-hour forecast or an indoor/missing note."""
    now = now or pd.Timestamp(datetime.now(timezone.utc))
    rows = []
    cache = {}
    for g in upcoming(games, now, days).itertuples(index=False):
        roof = str(getattr(g, "roof", "") or "").lower()
        base = {"game_id": g.game_id, "kickoff_utc": g.kickoff_utc, "fetched_at": now,
                "stadium": getattr(g, "stadium", None), "roof": roof or None,
                "temp_f": None, "wind_mph": None, "gust_mph": None, "precip_prob": None,
                "precip_in": None, "status": "", "source": "open-meteo forecast"}
        if roof in ("dome", "closed"):
            rows.append({**base, "status": "indoor", "source": "schedule roof"})
            continue
        v = VENUES.get(getattr(g, "stadium", None))
        if v is None:
            rows.append({**base, "status": "venue not in travel.VENUES; no forecast"})
            continue
        key = (round(v[0], 3), round(v[1], 3))
        if key not in cache:
            cache[key] = fetch(v[0], v[1])
        h = cache[key]["hourly"]
        times = pd.to_datetime(h["time"]).tz_localize("UTC")
        k = times.searchsorted(g.kickoff_utc.floor("h"))
        if k >= len(times):
            rows.append({**base, "status": "kickoff beyond forecast horizon"})
            continue
        rows.append({**base, "temp_f": h["temperature_2m"][k], "wind_mph": h["wind_speed_10m"][k],
                     "gust_mph": h["wind_gusts_10m"][k],
                     "precip_prob": h["precipitation_probability"][k],
                     "precip_in": h["precipitation"][k],
                     "status": "retractable roof (may be closed)" if roof in ("open", "retractable")
                     else ("outdoor" if roof == "outdoors" else "roof not listed (may be indoor)")})
    return pd.DataFrame(rows)


def save(rows: pd.DataFrame) -> None:
    if rows.empty:
        return
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = pd.Timestamp(rows["fetched_at"].iloc[0]).strftime("%Y%m%dT%H%M%SZ")
    rows.to_parquet(RAW_DIR / f"forecast_{stamp}.parquet", index=False)
    old = pd.read_parquet(LATEST) if LATEST.exists() else pd.DataFrame()
    allr = pd.concat([old, rows], ignore_index=True) if len(old) else rows
    allr = allr[pd.to_datetime(allr["fetched_at"], utc=True) < pd.to_datetime(allr["kickoff_utc"], utc=True)]
    allr = allr.sort_values("fetched_at").drop_duplicates("game_id", keep="last")
    allr.to_parquet(LATEST, index=False)


def latest_forecast(game_id: str) -> dict | None:
    """Latest saved pre-kickoff forecast for a game (None if never pulled)."""
    if not LATEST.exists():
        return None
    w = pd.read_parquet(LATEST)
    r = w[w["game_id"] == game_id]
    return r.iloc[0].to_dict() if len(r) else None


def describe(fc: dict | None) -> str:
    if not fc:
        return "Weather: no forecast saved for this game. " + NOTE
    if fc["status"] == "indoor":
        return "Weather: indoor (roof closed/dome). " + NOTE
    if fc.get("temp_f") is None or pd.isna(fc.get("temp_f")):
        return f"Weather: {fc['status']}. " + NOTE
    return (f"Weather forecast for kickoff (pulled {pd.Timestamp(fc['fetched_at']):%Y-%m-%d %H:%M UTC}): "
            f"{fc['temp_f']:.0f}°F, wind {fc['wind_mph']:.0f} mph (gusts {fc['gust_mph']:.0f}), "
            f"precipitation {fc['precip_prob']:.0f}% / {fc['precip_in']:.2f} in"
            + (f"; {fc['status']}" if fc["status"] != "outdoor" else "") + ". " + NOTE)


def main(argv=None):
    from .features import read_processed
    ap = argparse.ArgumentParser(description="Pull kickoff weather forecasts for upcoming games")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--dry-run", action="store_true", help="list the games, no API call")
    a = ap.parse_args(argv)
    games = read_processed("games")
    now = pd.Timestamp(datetime.now(timezone.utc))
    up = upcoming(games, now, a.days)
    if a.dry_run:
        print(up[["game_id", "kickoff_utc", "stadium", "roof"]].to_string(index=False))
        return
    rows = forecast_rows(games, now, a.days)
    save(rows)
    for r in rows.itertuples(index=False):
        print(f"{r.game_id:18s} {describe(r._asdict()).split('. Forecast only')[0]}")
    print(f"saved {len(rows)} rows -> {LATEST}")


if __name__ == "__main__":
    main()
