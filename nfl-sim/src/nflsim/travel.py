"""Milestone 5 item 3: travel distance and time-zone shift (pregame-known).

Venue = the schedule's `stadium` for the game (nflverse), looked up in VENUES
by name (stadium_id as a fallback). A team's home base for a season is the
stadium of most of its non-neutral home games that season (so the Raiders are
in Oakland through 2019, the Chargers in San Diego in 2016, etc.); a season
with no home game yet uses the team's latest known base.

Per team-game:
  travel_mi  great-circle miles from the team's home base to the venue
  tz_shift   venue UTC offset minus home-base UTC offset, in hours
             (standard time; daylight-saving differences are ignored)

Coordinates are the stadiums' published locations (good to about a mile);
`tz` is the standard-time UTC offset of the venue's city. A venue missing from
the table falls back to the home team's base and is flagged
(`venue_known = 0`).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# name -> (lat, lon, standard-time UTC offset)
VENUES: dict[str, tuple[float, float, float]] = {
    "Georgia Dome": (33.7577, -84.4008, -5),
    "Mercedes-Benz Stadium": (33.7554, -84.4009, -5),
    "M&T Bank Stadium": (39.2780, -76.6227, -5),
    "Gillette Stadium": (42.0909, -71.2643, -5),
    "Highmark Stadium": (42.7738, -78.7870, -5),
    "New Era Field": (42.7738, -78.7870, -5),
    "Bank of America Stadium": (35.2258, -80.8528, -5),
    "Soldier Field": (41.8623, -87.6167, -6),
    "Paul Brown Stadium": (39.0954, -84.5160, -5),
    "Paycor Stadium": (39.0954, -84.5160, -5),
    "FirstEnergy Stadium": (41.5061, -81.6995, -5),
    "Huntington Bank Field": (41.5061, -81.6995, -5),
    "AT&T Stadium": (32.7473, -97.0945, -6),
    "Empower Field at Mile High": (39.7439, -105.0201, -7),
    "Sports Authority Field at Mile High": (39.7439, -105.0201, -7),
    "Ford Field": (42.3400, -83.0456, -5),
    "Deutsche Bank Park": (50.0686, 8.6455, 1),
    "Allianz Arena": (48.2188, 11.6247, 1),
    "FC Bayern Munich Stadium": (48.2188, 11.6247, 1),
    "Lambeau Field": (44.5013, -88.0622, -6),
    "NRG Stadium": (29.6847, -95.4107, -6),
    "Reliant Stadium": (29.6847, -95.4107, -6),
    "Lucas Oil Stadium": (39.7601, -86.1639, -5),
    "EverBank Field": (30.3239, -81.6373, -5),
    "EverBank Stadium": (30.3239, -81.6373, -5),
    "TIAA Bank Stadium": (30.3239, -81.6373, -5),
    "Tottenham Hotspur Stadium": (51.6043, -0.0664, 0),
    "Tottenham Stadium": (51.6043, -0.0664, 0),
    "Arrowhead Stadium": (39.0489, -94.4839, -6),
    "GEHA Field at Arrowhead Stadium": (39.0489, -94.4839, -6),
    "SoFi Stadium": (33.9535, -118.3392, -8),
    "StubHub Center": (33.8644, -118.2611, -8),
    "Los Angeles Memorial Coliseum": (34.0141, -118.2879, -8),
    "Wembley Stadium": (51.5560, -0.2796, 0),
    "Twickenham Stadium": (51.4559, -0.3415, 0),
    "Bernabeu": (40.4531, -3.6883, 1),
    "Melbourne Cricket Ground": (-37.8200, 144.9834, 10),
    "Azteca Stadium": (19.3029, -99.1505, -6),
    "Estadio Banorte": (19.3029, -99.1505, -6),
    "Hard Rock Stadium": (25.9580, -80.2389, -5),
    "U.S. Bank Stadium": (44.9736, -93.2575, -6),
    "Nissan Stadium": (36.1665, -86.7713, -6),
    "Caesars Superdome": (29.9511, -90.0812, -6),
    "Mercedes-Benz Superdome": (29.9511, -90.0812, -6),
    "MetLife Stadium": (40.8135, -74.0745, -5),
    "Oakland-Alameda County Coliseum": (37.7516, -122.2005, -8),
    "Ring Central Coliseum": (37.7516, -122.2005, -8),
    "Lincoln Financial Field": (39.9008, -75.1675, -5),
    "State Farm Stadium": (33.5276, -112.2626, -7),
    "University of Phoenix Stadium": (33.5276, -112.2626, -7),
    "Acrisure Stadium": (40.4468, -80.0158, -5),
    "Heinz Field": (40.4468, -80.0158, -5),
    "Maracana Stadium": (-22.9121, -43.2302, -3),
    "Arena Corinthians": (-23.5453, -46.4742, -3),
    "Qualcomm Stadium": (32.7831, -117.1196, -8),
    "CenturyLink Field": (47.5952, -122.3316, -8),
    "Lumen Field": (47.5952, -122.3316, -8),
    "Levi's Stadium": (37.4033, -121.9694, -8),
    "Raymond James Stadium": (27.9759, -82.5033, -5),
    "Allegiant Stadium": (36.0909, -115.1833, -8),
    "FedExField": (38.9077, -76.8645, -5),
    "Northwest Stadium": (38.9077, -76.8645, -5),
    "Stade de France": (48.9245, 2.3602, 1),
}


def haversine_miles(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = (np.radians(np.asarray(x, float)) for x in (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 3958.8 * 2 * np.arcsin(np.sqrt(a))


def _venue(stadium, stadium_id, by_id: dict):
    if isinstance(stadium, str) and stadium in VENUES:
        return VENUES[stadium]
    if isinstance(stadium_id, str) and stadium_id in by_id:
        return by_id[stadium_id]
    return None


def travel_features(games: pd.DataFrame) -> pd.DataFrame:
    """One row per (game_id, team): travel_mi, tz_shift, venue_known.

    `games` needs: game_id, season, gameday, home_team, away_team, neutral,
    stadium, stadium_id. Venue and home base are schedule facts known before
    the game."""
    g = games.sort_values(["gameday", "game_id"]).reset_index(drop=True)
    # stadium_id -> coordinates of its usual (home, non-neutral) venue name
    by_id = {}
    hm = g[g["neutral"] == 0]
    for sid, x in hm.groupby("stadium_id"):
        v = _venue(x["stadium"].mode().iloc[0], None, {})
        if v is not None:
            by_id[sid] = v
    # home base per (team, season): most common venue of non-neutral home games
    base = {}
    for (t, s), x in hm.groupby(["home_team", "season"]):
        vs = [_venue(a, b, by_id) for a, b in zip(x["stadium"], x["stadium_id"])]
        vs = [v for v in vs if v is not None]
        if vs:
            base[(t, s)] = max(set(vs), key=vs.count)
    latest = {}
    rows = []
    for r in g.itertuples(index=False):
        for t in (r.home_team, r.away_team):
            if (t, r.season) in base:
                latest[t] = base[(t, r.season)]
        v = _venue(r.stadium, r.stadium_id, by_id)
        known = v is not None
        for t in (r.home_team, r.away_team):
            b = base.get((t, r.season), latest.get(t))
            vv = v if known else base.get((r.home_team, r.season), latest.get(r.home_team))
            if b is None or vv is None:
                rows.append((r.game_id, t, np.nan, np.nan, int(known)))
                continue
            mi = float(haversine_miles(b[0], b[1], vv[0], vv[1]))
            tz = float((vv[2] - b[2] + 12) % 24 - 12)   # wrap to [-12, 12)
            rows.append((r.game_id, t, mi, tz, int(known)))
    return pd.DataFrame(rows, columns=["game_id", "team", "travel_mi", "tz_shift", "venue_known"])
