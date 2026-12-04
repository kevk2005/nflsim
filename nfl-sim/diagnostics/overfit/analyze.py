"""Verdicts per check from results.parquet (see compare.py).

in-sample  = full-fit sim vs real 2023-25
held-out   = 2023-24-fit sim vs real 2025
drift      = real 2025 vs real 2023-24
train      = 2023-24-fit sim vs real 2023-24 (held-out = train - drift, exactly)
se         = bootstrap SE of the real 2025 value (games resampled), same units as the error

Verdict (checks with a tolerance):
  OK              held-out within tolerance, or within 2 SE of 2025 sampling noise
  league change   held-out misses, but by no more than the real drift + 2 SE
  likely overfit  held-out misses by more than the real drift + 2 SE
Info-only rows (no standing tolerance): "OK" if within drift + 2 SE, else "likely overfit".
"""
from pathlib import Path

import numpy as np
import polars as pl

HERE = Path(__file__).parent


def verdicts() -> pl.DataFrame:
    d = pl.read_parquet(HERE / "results.parquet")
    rel = (d["kind"] == "rel").to_numpy()
    r2325, r2324, r25 = (d[c].to_numpy() for c in ("r2325", "r2324", "r25"))
    sf, sh, se = d["s_full"].to_numpy(), d["s_ho"].to_numpy(), d["se25"].to_numpy()

    def err(s, r):
        return np.where(rel, (s - r) / np.where(r == 0, np.nan, r), s - r)
    ins, ho, drift, train = err(sf, r2325), err(sh, r25), err(r25, r2324), err(sh, r2324)
    se_u = np.where(rel, se / np.abs(np.where(r25 == 0, np.nan, r25)), se)
    tol = d["tol"].cast(pl.Float64, strict=False).to_numpy()
    has_tol = np.isfinite(tol)
    pass_in = np.where(has_tol, np.abs(ins) <= tol, True)
    noise = 2 * np.nan_to_num(se_u, nan=0.0)
    ok = np.where(has_tol, (np.abs(ho) <= tol) | (np.abs(ho) <= noise), np.abs(ho) <= np.abs(drift) + noise)
    league = ~ok & (np.abs(ho) <= np.abs(drift) + noise)
    v = np.where(ok, "OK", np.where(league, "league change", "likely overfit"))
    flag = has_tol & pass_in & (v == "likely overfit")
    return d.with_columns(ins=pl.Series(ins), ho=pl.Series(ho), drift=pl.Series(drift), train=pl.Series(train),
                          se_u=pl.Series(se_u), pass_in=pl.Series(pass_in), verdict=pl.Series(v),
                          flag=pl.Series(flag), has_tol=pl.Series(has_tol))


if __name__ == "__main__":
    v = verdicts()
    pl.Config.set_tbl_rows(200); pl.Config.set_tbl_width_chars(260); pl.Config.set_fmt_str_lengths(60)
    print(v.group_by("family", "verdict").len().sort("family", "verdict"))
    print(v.filter(pl.col("verdict") != "OK").select("family", "group", "check", "tol", "kind", "r2324", "r25",
                                                      "s_ho", "ins", "ho", "drift", "train", "se_u", "verdict", "flag"))
