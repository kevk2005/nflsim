"""Load nflverse play-by-play and label every play the way the play-by-play engine sees it.

Used by both the fitter (fit.py) and the Stage-1 targets (validate.py), so the real numbers and the
simulated numbers are computed from the same definitions.

Walk-forward: every loader takes ``as_of`` (a date). Only games played strictly before it are kept.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Live-ball / pre-snap penalty classes the engine draws (see engine.PEN_*).
PRE_OFF = {"False Start", "Delay of Game", "Illegal Motion", "Illegal Formation", "Illegal Shift",
           "Offensive Too Many Men on Field", "Illegal Substitution", "Offensive Offside"}
PRE_DEF = {"Defensive Offside", "Neutral Zone Infraction", "Encroachment",
           "Defensive Too Many Men on Field", "Defensive Delay of Game"}
DEF_SPOT = {"Defensive Pass Interference"}
DEF_5_AUTO = {"Defensive Holding", "Illegal Contact", "Illegal Use of Hands"}
DEF_15 = {"Roughing the Passer", "Unnecessary Roughness", "Face Mask", "Horse Collar Tackle",
          "Unsportsmanlike Conduct", "Lowering the Head to Initiate Contact", "Taunting"}
OFF_10 = {"Offensive Holding", "Offensive Pass Interference", "Illegal Block Above the Waist",
          "Tripping", "Chop Block", "Clipping", "Illegal Blindside Block", "Illegal Crackback",
          "Low Block", "Illegal Peelback"}
OFF_5_LIVE = {"Ineligible Downfield Pass", "Illegal Forward Pass", "Illegal Touch Pass",
              "Ineligible Downfield Kick"}
GROUNDING = {"Intentional Grounding"}

PEN_CLASSES = ["pre_off", "pre_def", "def_dpi", "def_5_auto", "def_15", "off_10", "off_5", "grounding"]


def pen_class(ptype: str | None, pen_team_is_off: bool) -> str | None:
    if ptype is None:
        return None
    if ptype in DEF_SPOT:
        return "def_dpi"
    if ptype in DEF_5_AUTO:
        return "def_5_auto" if not pen_team_is_off else None
    if ptype in GROUNDING:
        return "grounding"
    if ptype in PRE_OFF or (ptype in ("Delay of Game",) and pen_team_is_off):
        return "pre_off" if pen_team_is_off else "pre_def"
    if ptype in PRE_DEF:
        return "pre_def" if not pen_team_is_off else "pre_off"
    if ptype in DEF_15:
        return "def_15" if not pen_team_is_off else "off_10"
    if ptype in OFF_10:
        return "off_10" if pen_team_is_off else None
    if ptype in OFF_5_LIVE:
        return "off_5"
    return None


def _seasons_before(as_of: dt.date, n: int) -> list[int]:
    # The NFL season that contains as_of; completed seasons are the n before it,
    # plus the current one's games before as_of (rate tables want full seasons).
    cur = as_of.year if as_of.month >= 3 else as_of.year - 1
    return list(range(cur - n + 1, cur + 1))


def load_pbp(as_of: dt.date, n_seasons: int = 3, include_current: bool = False,
             seasons: list[int] | None = None) -> pl.DataFrame:
    """Regular-season plays from the last ``n_seasons`` completed seasons before ``as_of``.

    ``include_current`` adds the in-progress season's games played before ``as_of``.
    """
    if seasons is None:
        cur = as_of.year if as_of.month >= 3 else as_of.year - 1
        # A season counts as completed once its regular season is over (Jan of next year).
        seasons = list(range(cur - n_seasons, cur)) + ([cur] if include_current else [])
    seasons = list(seasons)
    from . import cache
    key = cache.value_key(str(as_of), seasons, cache.files_key([RAW / "pbp" / f"{s}.parquet" for s in seasons]),
                          cache.src_key(sys.modules[__name__]))
    return cache.get_or_make("pbp_labeled", key, lambda: _read_label(as_of, seasons), kind="parquet")


def _read_label(as_of: dt.date, seasons: list[int]) -> pl.DataFrame:
    frames = []
    for s in seasons:
        f = RAW / "pbp" / f"{s}.parquet"
        if f.exists():
            frames.append(_fix_timeout_order(pl.read_parquet(f)))
    d = pl.concat(frames, how="diagonal_relaxed").filter(pl.col("season_type") == "REG")
    d = d.with_columns(pl.col("game_date").str.to_date().alias("gdate"))
    d = d.filter(pl.col("gdate") < as_of)
    return label(d)


_TO_RE = re.compile(r"Timeout #\d by")


def _fix_timeout_order(f: pl.DataFrame) -> pl.DataFrame:
    """Since 2022 the feed gives most timeout rows a play_id out of sequence (e.g. a timeout at 1:52 numbered
    after the 1:52 snap), while the file's row order is right. Everything downstream sorts by play_id, so each
    timeout row gets the play_id of the play before it in file order + 0.5 (+0.1 per extra timeout in a row).
    Only timeout rows change: snaps keep their ids (FTN and participation join on them)."""
    is_to = (pl.col("timeout") == 1) & pl.col("desc").fill_null("").str.contains("Timeout #")
    f = f.with_columns(_to=is_to.fill_null(False))
    f = f.with_columns(_base=pl.when(~pl.col("_to")).then(pl.col("play_id")).forward_fill().over("game_id"))
    f = f.with_columns(_k=pl.col("_to").cast(pl.Int32).cum_sum().over(["game_id", "_base"]))
    return f.with_columns(play_id=pl.when(pl.col("_to") & pl.col("_base").is_not_null())
                          .then(pl.col("_base") + 0.4 + 0.1 * pl.col("_k")).otherwise(pl.col("play_id"))
                          ).drop("_to", "_base", "_k")


def label(d: pl.DataFrame) -> pl.DataFrame:
    """Add engine-style labels: kind, sd (offense score diff), clock fields, pass/run flags."""
    desc = pl.col("desc").fill_null("")
    is_pass_desc = desc.str.contains(r" pass |sacked|scrambles| pass$|spiked")
    d = d.with_columns(
        sd=pl.col("score_differential"),
        yl=pl.col("yardline_100"),
        togo=pl.col("ydstogo"),
        clock=pl.col("quarter_seconds_remaining"),
        hsecs=pl.col("half_seconds_remaining"),
        gsecs=pl.col("game_seconds_remaining"),
        to_off=pl.col("posteam_timeouts_remaining"),
        to_def=pl.col("defteam_timeouts_remaining"),
        is_timeout=(pl.col("timeout") == 1) & desc.str.contains("Timeout #"),
        two_pt=(pl.col("two_point_attempt") == 1).fill_null(False),
        pen_off=pl.col("penalty_team") == pl.col("posteam"),
    )
    pt = pl.col("play_type")
    kind = (
        pl.when(pl.col("two_pt")).then(pl.lit("two_pt"))
        .when(pt == "qb_kneel").then(pl.lit("kneel"))
        .when(pt == "qb_spike").then(pl.lit("spike"))
        .when(pt == "pass").then(pl.lit("pass"))
        .when(pt == "run").then(pl.lit("run"))
        .when(pt == "punt").then(pl.lit("punt"))
        .when(pt == "field_goal").then(pl.lit("fg"))
        .when(pt == "extra_point").then(pl.lit("xp"))
        .when(pt == "kickoff").then(pl.lit("kickoff"))
        .when(pl.col("is_timeout")).then(pl.lit("timeout"))
        .when((pt == "no_play") & desc.str.contains(r"(?i)punts|punt formation")).then(pl.lit("np_punt"))
        .when((pt == "no_play") & desc.str.contains(r"(?i)field goal")).then(pl.lit("np_fg"))
        .when((pt == "no_play") & desc.str.contains(r"(?i)extra point|TWO-POINT")).then(pl.lit("np_pat"))
        .when((pt == "no_play") & desc.str.contains(r"(?i)kicks")).then(pl.lit("np_kick"))
        .when((pt == "no_play") & (pl.col("penalty") == 1)).then(
            pl.when(is_pass_desc).then(pl.lit("np_pass"))
            .when(desc.str.contains(r"(?i) (left|right|up the middle|to [A-Z]+ \d+ for)")).then(pl.lit("np_run"))
            .otherwise(pl.lit("np_pre")))
        .otherwise(pl.lit("other"))
    )
    d = d.with_columns(kind=kind)
    # penalty class (accepted penalties)
    d = d.with_columns(
        pen_cls=pl.struct(["penalty_type", "pen_off", "penalty"]).map_elements(
            lambda r: pen_class(r["penalty_type"], bool(r["pen_off"])) if r["penalty"] == 1 else None,
            return_dtype=pl.Utf8),
    )
    # declined penalties parsed from text ("Penalty on X, Type, declined.")
    d = d.with_columns(
        declined_type=desc.str.extract(r"(?i)Penalty on [^,]+, ([^,]+), declined", 1),
        declined_team=desc.str.extract(r"(?i)Penalty on ([A-Z]{2,3})[-, ]", 1),
    )
    return d


def scrimmage(d: pl.DataFrame) -> pl.DataFrame:
    """Normal offensive snaps (runs and dropbacks), no two-point tries, kneels or spikes."""
    return d.filter(pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null()
                    & (pl.col("aborted_play").fill_null(0) == 0))


def load_ftn(seasons) -> pl.DataFrame:
    from . import cache
    seasons = list(seasons)
    key = cache.value_key(seasons, cache.files_key([RAW / "ftn" / f"{s}.parquet" for s in seasons]), cache.src_key(sys.modules[__name__]))
    return cache.get_or_make("ftn", key, lambda: _ftn(seasons), kind="parquet")


def _ftn(seasons) -> pl.DataFrame:
    cols = ["nflverse_game_id", "nflverse_play_id", "is_play_action", "is_screen_pass", "is_rpo", "is_throw_away",
            "is_qb_sneak", "n_blitzers", "n_pass_rushers", "is_drop"]
    # only the used columns: seasons differ in unused ones (e.g. a timestamp's time-zone label in 2026)
    fr = [pl.read_parquet(RAW / "ftn" / f"{s}.parquet", columns=cols) for s in seasons
          if (RAW / "ftn" / f"{s}.parquet").exists()]
    if not fr:   # seasons before FTN charting (2022): same columns, no rows
        return pl.DataFrame(schema={"game_id": pl.String, "play_id": pl.Float64, "is_play_action": pl.Boolean,
                                    "is_screen_pass": pl.Boolean, "is_rpo": pl.Boolean, "is_throw_away": pl.Boolean,
                                    "is_qb_sneak": pl.Boolean, "n_blitzers": pl.Int32, "n_pass_rushers": pl.Int32,
                                    "is_drop": pl.Boolean})
    f = pl.concat(fr, how="diagonal_relaxed")
    return f.select(
        pl.col("nflverse_game_id").alias("game_id"),
        pl.col("nflverse_play_id").cast(pl.Float64).alias("play_id"),
        "is_play_action", "is_screen_pass", "is_rpo", "is_throw_away", "is_qb_sneak", "n_blitzers",
        "n_pass_rushers", "is_drop",
    )


PARTICIPATION_SCHEMA = {"game_id": pl.String, "play_id": pl.Float64, "n_rb": pl.Int32, "n_te": pl.Int32, "n_wr": pl.Int32,
                        "offense_players": pl.String, "was_pressure": pl.Boolean, "number_of_pass_rushers": pl.Int32,
                        "defense_man_zone_type": pl.String, "defense_coverage_type": pl.String}


def load_participation(seasons) -> pl.DataFrame:
    from . import cache
    seasons = list(seasons)
    key = cache.value_key(seasons, cache.files_key([RAW / "participation" / f"{s}.parquet" for s in seasons]),
                          cache.src_key(sys.modules[__name__]))
    return cache.get_or_make("participation", key, lambda: _participation(seasons), kind="parquet")


def _participation(seasons) -> pl.DataFrame:
    fr = [pl.read_parquet(RAW / "participation" / f"{s}.parquet") for s in seasons
          if (RAW / "participation" / f"{s}.parquet").exists()]
    if not fr:   # season without a participation file yet (2026): same columns, no rows
        return pl.DataFrame(schema=PARTICIPATION_SCHEMA)
    p = pl.concat(fr, how="diagonal_relaxed")

    def cnt(pos):
        return (p["offense_personnel"].fill_null("").str.extract(rf"(\d+) {pos}\b", 1)
                .cast(pl.Int32, strict=False).fill_null(0))

    p = p.with_columns(n_rb=cnt("RB") + cnt("FB"), n_te=cnt("TE"), n_wr=cnt("WR"))
    return p.select(
        pl.col("nflverse_game_id").alias("game_id"), pl.col("play_id").cast(pl.Float64),
        "n_rb", "n_te", "n_wr", "offense_players", "was_pressure", "number_of_pass_rushers",
        "defense_man_zone_type", "defense_coverage_type",
    )


SINGLE_HIGH = {"COVER_0", "COVER_1", "COVER_3"}
TWO_HIGH = {"COVER_2", "2_MAN", "COVER_4", "COVER_6", "COVER_9"}


def personnel_group(n_rb, n_te, n_wr) -> np.ndarray:
    """0:11 1:12 2:21 3:13 4:22 5:10/empty 6:heavy/other."""
    n_rb, n_te, n_wr = map(np.asarray, (n_rb, n_te, n_wr))
    g = np.full(n_rb.shape, 6)
    g[(n_rb == 1) & (n_te == 1) & (n_wr == 3)] = 0
    g[(n_rb == 1) & (n_te == 2) & (n_wr == 2)] = 1
    g[(n_rb == 2) & (n_te == 1) & (n_wr == 2)] = 2
    g[(n_rb == 1) & (n_te == 3) & (n_wr == 1)] = 3
    g[(n_rb == 2) & (n_te == 2) & (n_wr == 1)] = 4
    g[(n_rb + n_te <= 1) & (n_wr >= 4)] = 5
    return g


# personnel id -> (n_rb, n_te, n_wr) used by the engine for the "other" group too
PERSONNEL = [(1, 1, 3), (1, 2, 2), (2, 1, 2), (1, 3, 1), (2, 2, 1), (0, 1, 4), (2, 3, 0)]
PERSONNEL_NAMES = ["11", "12", "21", "13", "22", "10/01", "heavy"]
