import time
import numpy as np, pandas as pd
from nflsim import pipeline as PP
from nflsim.team_model import fit_team_model
from nflsim.pass_tilt import team_tilt
ctx=PP.load_context()
for gid in ["2022_05_DAL_LA","2024_01_ARI_BUF"]:
    g=ctx.games[ctx.games.game_id==gid].iloc[0]; wk=ctx.games[(ctx.games.season==g.season)&(ctx.games.week==g.week)]
    cut=wk.gameday.min(); tm=fit_team_model(cut, ctx.drives, ctx.pat, ctx.gf)
    for v,pt in [(None,False),("R1b",False),("R2b",False),(None,True)]:
        t=time.time()
        sg=PP.simulate_game(ctx,gid,1000,seed=0,cutoff=cut,team_model=tm,mode="independent",qb_exits=False,qb_rush=v,pass_tilt=pt)
        tp=sg.players.teams[0]; st=sg.players.stats[0]; q=tp.qb_idx
        print(gid,v,pt,"m=%.2f"%tp.scr_mult,"tilt",tuple(round(x,3) for x in sg.sim and ()),
              "home QB pass_att %.1f rush_yds %.1f | home pts %.2f"%(st["pass_att"][:,q].mean(),st["rush_yards"][:,q].mean(),sg.sim.home_score.mean()),"%.1fs"%(time.time()-t))
    print("tilts", gid, round(team_tilt(ctx.drives, tm.pace, g.home_team, cut),3), round(team_tilt(ctx.drives, tm.pace, g.away_team, cut),3))
