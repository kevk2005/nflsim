import sys, numpy as np, pandas as pd
from nflsim import pipeline as PP, app_support as A
from nflsim.simulator import PASS_SHOCK_SD
Q=sys.argv[1]
E=pd.read_csv(f"{Q}/eligible_rows_today.csv"); E=E[E["mode"]=="independent"]
ST={"receiving yards":"rec_yards","receptions":"receptions","rushing yards":"rush_yards","rush attempts":"rush_att",
    "completions":"completions","pass attempts":"pass_att","passing tds":"pass_td","passing yards":"pass_yards"}
ctx=PP.load_context()
out={}
for lab,ps in (("base",0.0),("P1",PASS_SHOCK_SD)):
    rows=[]
    for gid,x in E.groupby("game_id"):
        sg=PP.simulate_game(ctx,gid,10000,seed=0,mode="independent",qb_exits=False,pass_shock=ps)
        x=x.copy()
        for i,r in x.iterrows():
            if r.market not in ST or pd.isna(r.player_id): continue
            for side,tp in sg.players.teams.items():
                if r.player_id in tp.ids:
                    s=sg.players.stats[side][ST[r.market]][:,tp.ids.index(r.player_id)]
                    over=str(r.label).find(" over ")>=0 or str(r.side).lower()=="over"
                    pw=(s>r.point).mean() if over else (s<r.point).mean()
                    x.at[i,"p_win"]=pw; x.at[i,"edge"]=pw-r.book_p
        x=x[~x.market.astype(str).isin(A.LOW_RELIABILITY)]; x=x[x.player_id.isna()|x.slot.isin(A.STARTER_SLOTS)]
        ps_=dict(zip(x.player_id,x.slot))
        rows.append(A.rank_cards(x,ps_,"gap").head(6))
    d=pd.concat(rows); q=d.slot.eq("QB1")
    print(f"{lab}: cards {len(d)}, QB1 {q.sum()} ({q.mean()*100:.0f}%), QB rushing {(q&d.market.isin(['rushing yards','rush attempts'])).sum()}, "
          f"QB passing {(q&~d.market.isin(['rushing yards','rush attempts'])).sum()}, mean gap QB {d[q].edge.mean()*100:.1f} vs other {d[~q].edge.mean()*100:.1f}")
