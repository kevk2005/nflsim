"""Game clock used between drives: last snap of a drive -> first snap of the next drive (includes the kick,
return, PAT, kickoff), by how the drive ended. Sim vs real, Q1-Q3 + early Q4 only (normal clock)."""
import datetime as dt
import polars as pl
from nflsim.pbp_engine import data as D

SNAPK = ["run", "complete", "incomplete", "sack", "scramble", "pass", "penalty", "kneel", "spike", "hail_mary"]


def sim_between(s):
    s = s.sort("g", "i")
    out = []
    for (g,), x in s.group_by(["g"], maintain_order=True):
        last = None; events = []
        for k, d_, pos, q, cl in zip(x["kind"], x["desc"], x["pos"], x["qtr"], x["clock"]):
            if k in SNAPK:
                if last is not None and (events or pos != last[1]) and q == last[2]:
                    lk, ld = last[3], last[4]
                    how = ("punt" if "punt" in events else "fg" if "fg" in events else "td" if ("xp" in events or "two_pt" in events)
                           else "downs" if "downs" in events else "turnover" if ("INTERCEPTED" in ld or "FUMBLE LOST" in ld) else "other")
                    out.append((how, last[2], last[0] - cl))
                last = (cl, pos, q, k, d_); events = []
            elif k in ("punt", "fg", "xp", "two_pt", "kickoff", "onside", "downs", "free_kick"):
                events.append(k)
                if k in ("punt", "fg"):
                    last = (last[0], last[1], last[2], k, d_) if last else None
    return pl.DataFrame(out, schema=["how", "qtr", "secs"], orient="row")


def real_between(d):
    k = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run", "np_pre", "kneel", "spike"]) & pl.col("down").is_not_null()
                 & ~pl.col("two_pt")).sort("game_id", "play_id")
    f = k.group_by("game_id", "fixed_drive", maintain_order=True).agg(
        first=pl.col("clock").first(), last=pl.col("clock").last(), q1=pl.col("qtr").first(), q2=pl.col("qtr").last(),
        res=pl.col("fixed_drive_result").first())
    f = f.with_columns(nfirst=pl.col("first").shift(-1).over("game_id"), nq=pl.col("q1").shift(-1).over("game_id"))
    f = f.filter(pl.col("q2") == pl.col("nq"))
    how = pl.col("res").replace_strict({"Punt": "punt", "Field goal": "fg", "Missed field goal": "fg", "Touchdown": "td",
                                        "Turnover on downs": "downs", "Turnover": "turnover", "Opp touchdown": "turnover"},
                                       default="other")
    return f.select(how=how, qtr=pl.col("q2"), secs=pl.col("last") - pl.col("nfirst"))


if __name__ == "__main__":
    s = pl.read_parquet(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
    d = D.load_pbp(dt.date(2026, 12, 3), 3)
    S, R = sim_between(s), real_between(d)
    R25 = real_between(d.filter(pl.col("season") == 2025))
    n_s, n_r, n25 = s["g"].n_unique(), d["game_id"].n_unique(), 272
    t = (S.group_by("how").agg(sim_n=pl.len() / n_s, sim_secs=pl.col("secs").mean())
         .join(R.group_by("how").agg(real_n=pl.len() / n_r, real_secs=pl.col("secs").mean()), on="how", how="full", coalesce=True)
         .join(R25.group_by("how").agg(real25_secs=pl.col("secs").mean()), on="how", how="full", coalesce=True)
         .with_columns(secs_per_game=(pl.col("sim_secs") - pl.col("real_secs")) * pl.col("sim_n")))
    with pl.Config(tbl_width_chars=200, float_precision=2, tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True):
        print(t.sort("sim_n", descending=True))
    print("total secs/game from between-drive gaps vs real 3yr:", round(t["secs_per_game"].sum(), 1))
