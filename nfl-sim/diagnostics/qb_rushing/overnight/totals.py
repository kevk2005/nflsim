import time, numpy as np, pandas as pd
from nflsim import pipeline as PP
from nflsim.simulator import PASS_SHOCK_SD
from nflsim.team_model import fit_team_model
t0=time.time(); ctx=PP.load_context()
g=ctx.games[ctx.games.season.isin([2024,2025])&ctx.games.label_home_score.notna()].sort_values("game_id")
g=g.iloc[::5]   # every 5th game, fixed before looking
rows=[]; cache={}
for r in g.itertuples():
    wk=ctx.games[(ctx.games.season==r.season)&(ctx.games.week==r.week)]; cut=wk.gameday.min()
    if cut not in cache: cache.clear(); cache[cut]=fit_team_model(cut, ctx.drives, ctx.pat, ctx.gf)
    tm=cache[cut]; real=r.label_home_score+r.label_away_score
    out={"game_id":r.game_id,"real":real}
    for lab,ps in (("base",0.0),("P1",PASS_SHOCK_SD)):
        s=PP.simulate_game(ctx,r.game_id,1000,seed=0,cutoff=cut,team_model=tm,mode="independent",qb_exits=False,pass_shock=ps).sim
        tot=s.home_score+s.away_score
        out[lab+"_mean"]=tot.mean(); out[lab+"_cov"]=np.quantile(tot,.1)<=real<=np.quantile(tot,.9); out[lab+"_sd"]=tot.std()
    rows.append(out)
d=pd.DataFrame(rows)
for lab in ("base","P1"):
    e=d[lab+"_mean"]-d.real
    print(f"{lab}: games {len(d)} total MAE {e.abs().mean():.2f} bias {e.mean():+.2f} sim SD {d[lab+'_sd'].mean():.2f} p10-p90 coverage {d[lab+'_cov'].mean():.2f}")
dd=(d.P1_mean-d.real).abs()-(d.base_mean-d.real).abs(); print(f"MAE change {dd.mean():+.3f} (SE {dd.std()/np.sqrt(len(dd)):.3f}); {time.time()-t0:.0f}s")
