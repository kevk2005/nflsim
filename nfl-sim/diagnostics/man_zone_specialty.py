"""Are there man / zone specialists?

1. Same season: corr(player's result vs man, result vs zone). High = one general skill.
2. Next season: does this year's vs-MAN result predict next year's vs-MAN result
   better than this year's vs-ZONE result does? If specialties are real, the
   same-coverage predictor should win.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from coverage_splits import plays  # noqa: E402

MIN = {"passer_player_id": 60, "receiver_player_id": 15}


def wc(x, y, w):
    m = np.isfinite(x) & np.isfinite(y)
    x, y, w = x[m], y[m], w[m]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return np.average((x - mx) * (y - my), weights=w) / np.sqrt(
        np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)), len(x)


def main():
    d = plays()
    d = d[d["man"].notna()]
    rows = []
    for who, metrics in (("passer_player_id", ["epa", "cpoe_v"]), ("receiver_player_id", ["ypt", "cpoe_v", "epa"])):
        for m in metrics:
            x = d[d[m].notna() & d[who].notna()]
            g = x.groupby([who, "season", "man"]).agg(v=(m, "mean"), n=(m, "size")).unstack("man")
            g = g[(g[("n", 0.0)] >= MIN[who]) & (g[("n", 1.0)] >= MIN[who])]
            s = pd.DataFrame({"man": g[("v", 1.0)], "zone": g[("v", 0.0)],
                              "nm": g[("n", 1.0)], "nz": g[("n", 0.0)]}).reset_index()
            w = 1 / (1 / s["nm"] + 1 / s["nz"])
            r_same, n_same = wc(s["man"].to_numpy(), s["zone"].to_numpy(), w.to_numpy())
            nx = s.assign(season=s["season"] - 1)
            j = s.merge(nx, on=[who, "season"], suffixes=("", "_next"))
            ww = np.ones(len(j))
            out = {"who": who.split("_")[0], "metric": m, "player_seasons": n_same,
                   "same_season_corr_man_vs_zone": r_same, "pairs": len(j)}
            for tgt in ("man", "zone"):
                for pred in ("man", "zone"):
                    out[f"next_{tgt}_from_{pred}"] = wc(j[pred].to_numpy(), j[f"{tgt}_next"].to_numpy(), ww)[0]
            rows.append(out)
    r = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(r.round(3).to_string(index=False))
    r.to_csv(Path(__file__).resolve().parent / "out" / "man_zone_specialty.csv", index=False)


if __name__ == "__main__":
    main()
