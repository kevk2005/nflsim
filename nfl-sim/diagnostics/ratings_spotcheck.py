"""Phase 1 spot checks: QB accuracy rating before a season vs what happened."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim.ratings import qb_accuracy as Q  # noqa: E402

CASES = [("Shedeur Sanders", 2025, "rookie, 5th round"), ("Shedeur Sanders", 2026, "2nd year"),
         ("Caleb Williams", 2024, "rookie, #1 pick"), ("Jayden Daniels", 2024, "rookie, #2 pick"),
         ("Bo Nix", 2024, "rookie, 1st round"), ("Drake Maye", 2025, "2nd year"),
         ("Aaron Rodgers", 2024, "veteran, age 40"), ("Aaron Rodgers", 2025, "age 41, NYJ->PIT"),
         ("Matthew Stafford", 2025, "veteran, age 37"), ("Joe Flacco", 2025, "veteran, age 40"),
         ("Sam Darnold", 2024, "team change CAR/SF->MIN"), ("Sam Darnold", 2025, "team change MIN->SEA"),
         ("Kirk Cousins", 2024, "team change MIN->ATL, Achilles"), ("Russell Wilson", 2024, "team change DEN->PIT"),
         ("Justin Fields", 2025, "team change PIT->NYJ"), ("Baker Mayfield", 2023, "team change LA->TB"),
         ("Geno Smith", 2025, "team change SEA->LV"), ("Daniel Jones", 2025, "team change NYG/MIN->IND")]


def main():
    t = pd.read_parquet(Q.TABLE)
    a = Q.attempts()
    pl_ = Q.players_table()
    rows = []
    for name, season, note in CASES:
        ids = pl_.loc[(pl_["display_name"] == name) & (pl_["position"] == "QB"), "gsis_id"]
        if ids.empty:
            continue
        pid = ids.iloc[0]
        x = a[(a["passer_player_id"] == pid) & (a["season"] == season)]
        if x.empty:
            continue
        first = x["gameday"].min()
        team = x.sort_values("gameday")["posteam"].iloc[0]
        h = t[(t["player_id"] == pid) & (t["after"] < first)]
        if len(h):
            r = h.iloc[-1]
            est = r["est_new"] if r["team_last"] != team else r["est"]
            tr = r["trust"]
        else:
            est, tr = Q.draft_group([pid]).map(lambda g: {"r1": -0.019, "r2_3": -0.022, "r4_7": -0.0586,
                                                         "undrafted": -0.0234}[g]).iloc[0], 0.0
        act = float((x["c"] - x["cp"]).mean())
        rows.append({"player": name, "season": season, "note": note, "attempts": len(x),
                     "rating_before_%": round(100 * est, 1), "trust": round(tr, 2),
                     "actual_cpoe_%": round(100 * act, 1), "err_rating": round(100 * (act - est), 1),
                     "err_baseline(0)": round(100 * act, 1)})
    d = pd.DataFrame(rows)
    print(d.to_string(index=False))
    print(f"\nmean |error|: rating {d['err_rating'].abs().mean():.2f} pts, baseline {d['err_baseline(0)'].abs().mean():.2f} pts")
    d.to_csv(ROOT / "diagnostics" / "out" / "ratings_spotcheck.csv", index=False)


if __name__ == "__main__":
    main()
