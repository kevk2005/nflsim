"""Stage 2 step 4: do teams have persistent timeout habits? Per team-game residual of timeout calls vs the
Stage 1 timeout tables (last 5:00 of halves, outside the end-of-half table), rated like the other tendencies.
Run from nfl-sim/: python diagnostics/stage2_timeout_tendencies.py"""
import datetime as dt, tomllib, numpy as np, polars as pl
from nflsim.pbp_engine import data as D, team_tendencies as TN
from nflsim.pbp_engine.fit import _snaps_with_next, _np, stops_clock, to_time_bucket, needs_clock, END_HALF_SECS
from nflsim.pbp_engine.features import score_band
cfg = tomllib.load(open("config/pbp_engine.toml", "rb"))
T = {k: np.asarray(cfg["timeouts"][k]) for k in ("offense", "defense")}
parts = []
for season in range(2018, 2027):
    d = D.load_pbp(dt.date(2026, 12, 3), seasons=[season])
    s = _snaps_with_next(d).filter(pl.col("next_clock").is_not_null() & (pl.col("next_pos") == pl.col("posteam"))
                                   & ~pl.col("kind").is_in(["punt", "fg"]))
    kind = s["kind"].to_numpy(); qtr = _np(s, "qtr"); cl = _np(s, "next_clock")
    stops = stops_clock(kind, _np(s, "incomplete_pass"), _np(s, "out_of_bounds"), qtr, cl, _np(s, "touchdown"),
                        ((_np(s, "interception") == 1) | (_np(s, "fumble_lost") == 1)).astype(float), _np(s, "penalty"))
    run = (~stops & np.isin(kind, ["run", "pass", "kneel"])).astype(int)
    tb = to_time_bucket(qtr, np.maximum(_np(s, "clock") - 6, 0)); ss = score_band(_np(s, "sd")); h = (qtr == 2).astype(int)
    to_by_off = s["to_by_off"].fill_null(False).to_numpy(); has = s["to_any"].to_numpy() > 0
    eh = (run == 1) & needs_clock(qtr, _np(s, "sd")) & (np.maximum(_np(s, "clock") - 6, 0) <= END_HALF_SECS)
    out = s.select("game_id", "posteam", "defteam", "gdate", "season")
    for who, called, avail in (("off", has & to_by_off, _np(s, "to_off") > 0), ("def", has & ~to_by_off, _np(s, "to_def") > 0)):
        p = T["offense" if who == "off" else "defense"][run, h, tb, ss]
        m = avail & ~eh & (tb < 4)          # timeout-relevant windows (last 5 min of halves), not end-of-half table
        out = out.with_columns(**{f"{who}_n": pl.Series(np.where(m, p * (1 - p), 0.0)),
                                  f"{who}_s": pl.Series(np.where(m, called - p, 0.0))})
    parts.append(out)
x = pl.concat(parts)
off = x.group_by(["game_id", "posteam", "gdate", "season"]).agg(pl.col("off_n").sum().alias("proe_n"), pl.col("off_s").sum().alias("proe_s"))
de = x.group_by(["game_id", "defteam", "gdate", "season"]).agg(pl.col("def_n").sum().alias("fourth_n"), pl.col("def_s").sum().alias("fourth_s")).rename({"defteam": "posteam"})
obs = off.join(de, on=["game_id", "posteam", "gdate", "season"], how="full", coalesce=True).fill_null(0.0)
obs = obs.with_columns(pace_n=pl.lit(0.0), pace_s=pl.lit(0.0)).sort(["gdate", "game_id", "posteam"])
prep = TN._Prep(obs, TN.coaches())
for kind, lab in (("proe", "offense timeouts"), ("fourth", "defense timeouts")):
    best, bl = None, None
    for K in (2, 5, 10, 20, 40, 80, 160):
        for hl in (8, 20, 50):
            for cc in (0.3, 1.0):
                p = TN.TendParams(K=K, halflife=hl, season_carry=0.6, coach_carry=cc)
                l, l0, n = TN.score(prep, kind, p)
                if bl is None or l < bl:
                    best, bl, b0 = p, l, l0
    print(lab, "tuning skill %.4f" % (1 - bl / b0), best)
    for yr in (2025, 2026):
        l, l0, n = TN.score(prep, kind, best, (yr, yr)); print("   holdout", yr, "skill %.4f n %d" % (1 - l / l0, n))
