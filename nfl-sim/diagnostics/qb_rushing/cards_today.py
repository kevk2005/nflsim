"""Today's site cards (read only): every card of every not-yet-started game, both main Modes and the v2.2 Mode,
with each book's own line/price text, the median price, no-vig book %, one-sided flag. Writes CSVs (odds data:
never in git) to the given folder and prints aggregates."""
import sys

import numpy as np
import pandas as pd

from nflsim import odds as O
from nflsim import site_cards_archive as C
from nflsim import site_results as SR
from nflsim import site_v22 as V22

out = sys.argv[1]
man = SR.read_json(SR.RESULTS / "manifest.json")
now = pd.Timestamp.now(tz="UTC")
BK = ["draftkings", "fanduel", "betmgm"]
cards, allrows = [], []
for gid, gm in man["games"].items():
    if pd.Timestamp(gm["kickoff"]) <= now:
        continue
    for mode in C.MODES:
        s = SR.load_summary(gid, mode)
        p, _ = SR.load_priced(gid, mode)
        ps = s.get("pslot") or {}
        c = C.cards(p, ps)
        cards.append(c.assign(game_id=gid, mode=mode, slot=c["player_id"].map(ps), pos=c["player_id"].map(s.get("ppos") or {})))
        h = p[p["offered"] & p["p_win"].notna() & p["modal"] & ~p["alternate"] & p["priceable"]]
        allrows.append(h.assign(game_id=gid, mode=mode, slot=h["player_id"].map(ps), pos=h["player_id"].map(s.get("ppos") or {})))
    # v2.2 Mode, as the page computes it (streamlit_app.v22_priced)
    g = V22.game(gid)
    if g:
        props_, pctl = V22.player_rows(gid, g["_tag"])
        b = SR.load_board(gid)
        if len(b) and len(props_):
            b = b.copy()
            b["p_win"] = np.nan
            for i, row in b.iterrows():
                if not (row["offered"] and row["priceable"]):
                    continue
                r = V22.leg_prob(row["leg"], g, props_, pctl)
                if r is None:
                    continue
                pw, pp = r
                b.at[i, "p_win"] = pw
                b.at[i, "edge"] = pw - row["book_p"]
            ps = dict(zip(props_["player_id"], props_["slot"]))
            c = C.cards(b, ps)
            cards.append(c.assign(game_id=gid, mode="v2.2", slot=c["player_id"].map(ps)))
            h = b[b["offered"] & b["p_win"].notna() & b["modal"] & ~b["alternate"] & b["priceable"]]
            allrows.append(h.assign(game_id=gid, mode="v2.2", slot=h["player_id"].map(ps)))
cols = ["game_id", "mode", "group", "market", "label", "side", "point", "price", "book_p", "book_p_vig", "p_win", "edge",
        "n_books", "player_id", "slot", "pos"] + [f"bk_{b}" for b in BK]
D = pd.concat(cards, ignore_index=True)
A = pd.concat(allrows, ignore_index=True)
D = D[[c for c in cols if c in D.columns]]
A = A[[c for c in cols if c in A.columns]]
D.to_csv(f"{out}/cards_today.csv", index=False)
A.to_csv(f"{out}/eligible_rows_today.csv", index=False)
print("cards by mode:", D.groupby("mode").size().to_dict())
pr = D[D["player_id"].notna()]
print("prop cards by mode x slot:")
print(pr.groupby(["mode", "slot"]).size().unstack(fill_value=0).to_string())
print("v1 Modes QB1 cards by market:", pr[(pr["slot"] == "QB1") & pr["mode"].isin(C.MODES)]["market"].value_counts().to_dict())
print("v2.2 QB1 cards by market:", pr[(pr["slot"] == "QB1") & (pr["mode"] == "v2.2")]["market"].value_counts().to_dict())
print("time", now)
