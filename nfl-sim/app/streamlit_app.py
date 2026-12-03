"""NFL Sim — betting-platform UI.

Run:  streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import os

# Streamlit reloads a changed library module only if it lives under this script's
# folder or on PYTHONPATH (read at check time). Put src/ there so edits to nflsim
# are picked up by a running server instead of needing a restart.
_SRC = str(Path(__file__).resolve().parents[1] / "src")
if _SRC not in os.environ.get("PYTHONPATH", "").split(os.pathsep):
    os.environ["PYTHONPATH"] = os.pathsep.join(x for x in (_SRC, os.environ.get("PYTHONPATH", "")) if x)

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from nflsim import app_support as A
from nflsim import odds as O
from nflsim.ingest import PROCESSED
from nflsim.markets import PUSH, VOID, WIN

st.set_page_config(page_title="NFL Sim", layout="wide", page_icon="🏈")

# ── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── global ── */
.block-container { padding-top: 5rem !important; }  /* clear the fixed top toolbar */
h1, h2, h3 { letter-spacing: -.3px; }

/* ── game header card ── */
.gh {
    background: linear-gradient(135deg, #161c27 0%, #0d1a30 100%);
    border: 1px solid #1e2d44;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 10px;
}
.gh-team { font-size: 22px; font-weight: 800; color: #f1f5f9; }
.gh-at   { font-size: 15px; color: #475569; padding: 0 10px; }
.gh-meta { font-size: 12px; color: #64748b; margin-top: 4px; }

/* ── weather pill ── */
.wx { display:inline-flex; align-items:center; gap:5px;
      background:#1e2d44; border-radius:20px; padding:4px 10px;
      font-size:12px; color:#94a3b8; margin-top:6px; }
.wx-hot  { color:#fb923c; }
.wx-cold { color:#60a5fa; }
.wx-wind { color:#a78bfa; }

/* ── odds badge ── */
.odd  { display:inline-block; background:#1e2d44; color:#f1f5f9;
        padding:3px 9px; border-radius:6px; font-size:13px;
        font-family:'Courier New',monospace; font-weight:700; }
.odd-g { background:#052e16; color:#4ade80; }   /* positive EV */
.odd-r { background:#2d0a0a; color:#f87171; }   /* negative EV */

/* ── edge pill ── */
.ev-g { color:#4ade80; font-weight:700; font-size:13px; }
.ev-r { color:#f87171; font-weight:700; font-size:13px; }
.ev-n { color:#64748b; font-size:13px; }

/* ── section card ── */
.card {
    background:#161c27;
    border:1px solid #1e2d44;
    border-radius:10px;
    padding:16px 18px;
    margin:6px 0;
}

/* ── bet-slip row ── */
.slip-row {
    display:flex; justify-content:space-between; align-items:center;
    padding:8px 0; border-bottom:1px solid #1e2d44;
    font-size:13px;
}
.slip-row:last-child { border-bottom: none; }

/* ── status badge ── */
.badge-win    { background:#052e16; color:#4ade80; border-radius:4px; padding:2px 7px; font-size:12px; font-weight:700; }
.badge-loss   { background:#2d0a0a; color:#f87171; border-radius:4px; padding:2px 7px; font-size:12px; font-weight:700; }
.badge-push   { background:#1e2d44; color:#94a3b8; border-radius:4px; padding:2px 7px; font-size:12px; font-weight:700; }
.badge-pend   { background:#1c1f27; color:#60a5fa; border-radius:4px; padding:2px 7px; font-size:12px; font-weight:700; }

/* ── metric card border ── */
[data-testid="stMetric"] {
    background: #161c27 !important;
    border: 1px solid #1e2d44 !important;
    border-radius: 10px !important;
    padding: 12px 14px !important;
}

/* ── sidebar ── */
[data-testid="stSidebar"] { background: #0d1117 !important; }
[data-testid="stSidebar"] > div { padding-top: 1rem; }

/* ── tab strip ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 2px;
    background: #0d1117;
    border-bottom: 1px solid #1e2d44;
}
.stTabs [data-baseweb="tab"] {
    color: #64748b;
    font-size: 13px;
    font-weight: 600;
    padding: 8px 16px;
    border-radius: 6px 6px 0 0;
}
.stTabs [aria-selected="true"] {
    background: #161c27 !important;
    color: #f1f5f9 !important;
    border-bottom: 2px solid #3b82f6 !important;
}

/* ── parlay builder ── */
.pb-summary { background:#161c27; border:1px solid #1e2d44; border-radius:10px;
              padding:10px 14px; margin-bottom:10px; font-size:14px; color:#e2e8f0; }
.pb-colhead, .pb-th { font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;
                      letter-spacing:.6px; padding:2px 0; }
.pb-colhead { text-align:center; }
.pb-team { font-size:16px; font-weight:800; color:#f1f5f9; }
.pb-mkt { font-size:15px; font-weight:700; color:#f1f5f9; margin:18px 0 4px;
          padding-bottom:4px; border-bottom:1px solid #1e2d44; }
.pb-n { display:inline-block; background:#1e2d44; color:#94a3b8; border-radius:10px;
        padding:0 8px; font-size:11px; font-weight:700; margin-left:6px; vertical-align:middle; }
.pb-td { font-size:13px; color:#cbd5e1; white-space:nowrap; overflow:hidden;
         text-overflow:ellipsis; }
.pb-player { color:#f1f5f9; font-weight:600; }
.pb-num { font-family:'Courier New',monospace; font-weight:700; }
.pb-empty { text-align:center; color:#334155; }
.pb-sliphead { font-size:17px; font-weight:800; color:#f1f5f9; padding-top:4px; }
.pb-slipleg { font-size:13px; color:#e2e8f0; line-height:1.3; }
/* price cells: compact, monospace buttons; selected = primary (blue) */
.st-key-pb_content button, .st-key-pb_sliplegs button { min-height:34px; padding:2px 8px; }
.st-key-pb_content button p { font-family:'Courier New',monospace; font-weight:700; font-size:13px;
                              white-space:pre; }
.st-key-pb_content [data-testid="stExpander"] summary p { font-family:inherit; font-weight:400; }
.st-key-pb_content [data-testid="stHorizontalBlock"] { gap:6px; margin-bottom:-8px; }
/* sticky slip: the column stretches to the row height so the slip can stick */
[data-testid="stColumn"]:has(.st-key-pb_slip) { align-self:stretch; }
[data-testid="stColumn"]:has(.st-key-pb_slip) > [data-testid="stVerticalBlock"] { height:100%; }
.st-key-pb_slip { position:sticky; top:4.2rem; z-index:5; max-height:calc(100vh - 5rem);
                  overflow-y:auto; background:#11161f; border:1px solid #1e2d44; border-radius:12px;
                  padding:12px 12px 14px; }
.st-key-pb_slip [data-testid="stMetric"] { padding:8px 10px !important; }
.st-key-pb_slip [data-testid="stMetricValue"] { font-size:20px; }
/* narrow screens: slip becomes a bottom drawer */
.st-key-pb_sliplegs button { padding:2px 4px; min-width:34px; }
@media (max-width: 640px) {
  .st-key-pb_slip { position:fixed; top:auto; bottom:0; left:0; right:0; max-height:45vh;
                    border-radius:12px 12px 0 0; box-shadow:0 -8px 24px rgba(0,0,0,.5); }
  .block-container { padding-bottom:48vh !important; }
  /* keep table rows and slip rows side by side instead of stacking every column */
  .st-key-pb_content [data-testid="stHorizontalBlock"],
  .st-key-pb_slip [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; gap:4px; }
  .st-key-pb_content [data-testid="stColumn"],
  .st-key-pb_slip [data-testid="stColumn"] { min-width:0 !important; width:auto !important; flex:1 1 0 !important; }
  .st-key-pb_content .pb-td, .st-key-pb_content .pb-th, .pb-colhead { font-size:11px; }
  .st-key-pb_content button p { font-size:11px; }
}

/* ── progress bar override ── */
.stProgress > div > div { background-color: #3b82f6 !important; }
</style>
""", unsafe_allow_html=True)


# ── chart helpers ────────────────────────────────────────────────────────────
_C = dict(
    background="transparent",
    axis={"gridColor": "#1e2d44", "labelColor": "#64748b", "titleColor": "#94a3b8", "domainColor": "#1e2d44"},
    legend={"labelColor": "#94a3b8", "titleColor": "#94a3b8", "padding": 6},
    title={"color": "#f1f5f9", "fontSize": 13, "fontWeight": 600},
    view={"strokeWidth": 0},
)
HOME_C, AWAY_C, NEUT_C, POS_C, NEG_C = "#3b82f6", "#a78bfa", "#334155", "#4ade80", "#f87171"


def _style_ev(v, lo=-0.1, hi=0.1):
    """CSS color for a numeric edge/EV value — no matplotlib needed."""
    try:
        f = float(v)
        if f > hi * 0.1:
            return f"color: {POS_C}; font-weight: 700"
        if f < lo * 0.1:
            return f"color: {NEG_C}; font-weight: 700"
    except Exception:
        pass
    return ""


def _style_corr(v):
    try:
        f = float(v)
        if f > 0.25:
            return "background-color: #0f2a0f; color: #4ade80"
        if f < -0.25:
            return "background-color: #2a0f0f; color: #f87171"
    except Exception:
        pass
    return ""


def _highlight_min_cols(df, cols, css="background-color: #052e16; color: #4ade80"):
    """Return a Styler with the minimum cell highlighted in each col — no matplotlib."""
    def _apply(s):
        return [css if v == s.min() else "" for v in s]
    return df.style.apply(_apply, subset=cols)


def _dc(chart):
    return chart.configure(**_C)


def margin_chart(margins: np.ndarray, away: str, home: str) -> alt.Chart:
    # Colour by winner. Done in pandas: after Altair bins `margin`, `datum.margin` no
    # longer exists, so a condition on it was always false and every bar was away-coloured.
    df = pd.DataFrame({"margin": margins})
    df["winner"] = np.where(df["margin"] > 0, home, np.where(df["margin"] < 0, away, "Tie"))
    base = alt.Chart(df).encode(
        x=alt.X("margin:Q", bin=alt.Bin(step=3), title="Margin  (home − away)"),
        y=alt.Y("count():Q", title="Simulations", stack=True),
        color=alt.Color("winner:N", scale=alt.Scale(domain=[home, away, "Tie"],
                                                     range=[HOME_C, AWAY_C, NEUT_C]),
                        legend=alt.Legend(title=None, orient="top-left")),
        tooltip=["winner:N", alt.Tooltip("margin:Q", bin=alt.Bin(step=3)), "count():Q"],
    )
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(
        color="#475569", strokeDash=[4, 3], strokeWidth=1
    ).encode(x="x:Q")
    return _dc((base.mark_bar(opacity=0.85) + zero).properties(height=200))


def scores_chart(home_s: np.ndarray, away_s: np.ndarray, home: str, away: str) -> alt.Chart:
    df = pd.concat([
        pd.DataFrame({"score": home_s, "team": home}),
        pd.DataFrame({"score": away_s, "team": away}),
    ])
    return _dc(
        # Overlaid, not stacked: xOffset is ignored on a binned quantitative axis, so the
        # bars were stacking and the y axis showed home+away counts combined.
        alt.Chart(df).mark_bar(opacity=0.55, binSpacing=0).encode(
            x=alt.X("score:Q", bin=alt.Bin(step=3), title="Score"),
            y=alt.Y("count():Q", title="Simulations", stack=None),
            color=alt.Color("team:N", scale=alt.Scale(domain=[home, away], range=[HOME_C, AWAY_C]),
                            legend=alt.Legend(title=None, orient="top-left")),
            tooltip=["team:N", alt.Tooltip("score:Q", bin=alt.Bin(step=3)), "count():Q"],
        ).properties(height=200)
    )


def props_chart(df: pd.DataFrame, h: int = 320) -> alt.Chart:
    d = df.copy()
    d["_color"] = d["edge"].apply(
        lambda e: "positive" if e > 0.01 else ("negative" if e < -0.01 else "neutral")
    )
    bar = alt.Chart(d).mark_bar(cornerRadiusTopRight=3, cornerRadiusBottomRight=3).encode(
        y=alt.Y("label:N", sort="-x", title=None,
                axis=alt.Axis(labelLimit=240, labelFontSize=11)),
        x=alt.X("p_win:Q", scale=alt.Scale(domain=[0, 1]), title="Win probability",
                axis=alt.Axis(format="%")),
        color=alt.Color("_color:N", scale=alt.Scale(
            domain=["positive", "negative", "neutral"],
            range=[POS_C, NEG_C, NEUT_C]
        ), legend=None),
        tooltip=[
            alt.Tooltip("label:N"),
            alt.Tooltip("p_win:Q", title="Sim %", format=".1%"),
            alt.Tooltip("market_p:Q", title="Market %", format=".1%"),
            alt.Tooltip("edge:Q", title="Edge", format="+.1%"),
            alt.Tooltip("book_odds:Q", title="Book odds", format="+.0f"),
        ],
    )
    mkt_line = alt.Chart(d).mark_tick(
        color="#f59e0b", thickness=2, size=12
    ).encode(
        y=alt.Y("label:N", sort="-x"),
        x=alt.X("market_p:Q"),
        tooltip=[alt.Tooltip("market_p:Q", title="Market implied", format=".1%")],
    )
    fifty = alt.Chart(pd.DataFrame({"x": [0.5]})).mark_rule(
        color="#334155", strokeDash=[4, 3], strokeWidth=1
    ).encode(x="x:Q")
    return _dc((bar + mkt_line + fifty).properties(height=max(h, len(d) * 24)))


def pnl_chart(done: pd.DataFrame) -> alt.Chart:
    d = done.sort_values("logged").copy()
    d["cum"] = d["profit/unit"].cumsum()
    d["color"] = (d["cum"] >= 0).map({True: POS_C, False: NEG_C})
    area = alt.Chart(d).mark_area(opacity=0.15, interpolate="step-after").encode(
        x=alt.X("logged:T", title=None),
        y=alt.Y("cum:Q", title="Cumulative P&L (units)"),
        color=alt.condition(alt.datum.cum >= 0, alt.value(POS_C), alt.value(NEG_C)),
    )
    line = alt.Chart(d).mark_line(strokeWidth=2, interpolate="step-after").encode(
        x="logged:T",
        y="cum:Q",
        color=alt.condition(alt.datum.cum >= 0, alt.value(POS_C), alt.value(NEG_C)),
    )
    pts = alt.Chart(d).mark_circle(size=60, opacity=0.9).encode(
        x="logged:T",
        y="cum:Q",
        color=alt.condition(alt.datum.cum >= 0, alt.value(POS_C), alt.value(NEG_C)),
        tooltip=["logged:T", alt.Tooltip("profit/unit:Q", format="+.2f"),
                 alt.Tooltip("cum:Q", title="Running P&L", format="+.2f")],
    )
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(
        color="#475569", strokeDash=[4, 3], strokeWidth=1
    ).encode(y="y:Q")
    return _dc((area + line + pts + zero).properties(height=220))


def calib_chart(cal, cal2=None, names=("model", "independence")) -> alt.Chart:
    rows = [{**c, "series": names[0]} for c in cal]
    if cal2:
        rows += [{**c, "series": names[1]} for c in cal2]
    d = pd.DataFrame(rows)
    dom = [names[0]] + ([names[1]] if cal2 else [])
    rng = [HOME_C] + (["#f59e0b"] if cal2 else [])
    ref = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(
        color=NEUT_C, strokeDash=[4, 3], strokeWidth=1).encode(x="x", y="y")
    enc = dict(
        x=alt.X("pred:Q", title="Predicted probability", scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("actual:Q", title="Actual frequency", scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("series:N", scale=alt.Scale(domain=dom, range=rng),
                        title=None, legend=alt.Legend(orient="top")),
        tooltip=["series:N", "bucket:N", alt.Tooltip("n:Q", format=","),
                 alt.Tooltip("pred:Q", format=".3f"), alt.Tooltip("actual:Q", format=".3f")],
    )
    return _dc((ref + alt.Chart(d).mark_line(strokeWidth=2).encode(**enc)
                + alt.Chart(d).mark_circle(size=70, stroke="white", strokeWidth=1.5).encode(**enc)
                ).properties(height=300))


def fmt_american(a) -> str:
    return "n/a" if a is None or not np.isfinite(a) else f"{a:+.0f}"


def _pct(p) -> str:
    return "" if p is None or pd.isna(p) else f"{100 * p:.1f}%"


def _rng(lo, hi) -> str:
    return "" if pd.isna(lo) or pd.isna(hi) else f"{100 * lo:.1f}–{100 * hi:.1f}%"


def _badge(status: str) -> str:
    css = {"win": "badge-win", "loss": "badge-loss", "push": "badge-push"}.get(
        str(status).lower(), "badge-pend")
    return f'<span class="{css}">{status}</span>'


# ── cached loaders ───────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading models…")
def context():
    from nflsim.pipeline import load_context
    return load_context()


@st.cache_data(show_spinner=False, ttl=60)
def snapshots():
    return A.load_snapshots()


@st.cache_data(show_spinner=False)
def names():
    from nflsim.pipeline import player_names
    return player_names()


@st.cache_resource(show_spinner="Simulating…", max_entries=8)
def simulated(game_id, n_sims, mode, qb_exits, seed):
    from nflsim.pipeline import simulate_game
    return simulate_game(context(), game_id, n_sims, seed=seed, mode=mode,
                         qb_exits=qb_exits, pass_shock=0.0)


@st.cache_data(show_spinner="Pricing markets…", max_entries=8)
def all_props_priced(game_id, n_sims, mode, qb_exits, seed, settlement):
    from nflsim.parlay import evaluate
    g = simulated(game_id, n_sims, mode, qb_exits, seed)
    ln, pr = snapshots()
    board = A.market_board_all(game_id, ln, pr, g.home_team, g.away_team)
    priceable = board[board["priceable"]].copy().reset_index(drop=True)
    if priceable.empty:
        return pd.DataFrame()
    legs  = [r["leg"] for _, r in priceable.iterrows()]
    prices = [float(r["price"]) for _, r in priceable.iterrows()]
    result = evaluate(g, legs, settlement, prices, None, None)
    rows = []
    for (_, row), rate in zip(priceable.iterrows(), result.leg_rates):
        dec = float(O.american_to_decimal(row["price"]))
        mkt_p = 1.0 / dec if dec > 1 else 0.5
        p_win = rate["p_win"]
        edge  = p_win - mkt_p
        pwin_d = rate.get("p_win_given_decided", p_win)
        fair   = O.fair_odds(pwin_d)["american"] if 0 < pwin_d < 1 else np.nan
        rows.append({
            "label": row["label"], "group": row["group"], "market": row["market"],
            "side": row["side"], "point": row["point"], "player_id": row["player_id"],
            "book_odds": row["price"], "market_p": mkt_p,
            "p_win": p_win, "p_push": rate["p_push"],
            "edge": edge, "fair_american": fair,
            "alternate": row["alternate"], "rid": A.row_id(row["leg"], row["group"], row["label"]),
        })
    return pd.DataFrame(rows)


@st.cache_data(show_spinner="Bootstrap refits…", max_entries=4)
def model_uncertainty(game_id, legs_key, legs, B, n_sims, mode, qb_exits, seed):
    from nflsim.parlay import bootstrap_model_uncertainty
    return bootstrap_model_uncertainty(context(), game_id, legs, B, n_sims, seed=seed,
                                       mode=mode, qb_exits=qb_exits, pass_shock=0.0)


def best_config() -> dict:
    p = PROCESSED / "prop_wf_best.json"
    return json.loads(p.read_text()) if p.exists() else {"mode": "independent", "qb_exits": "on"}


def _weather_row(game_id: str) -> dict | None:
    """Latest saved pre-kickoff forecast (python -m nflsim.weather). Info only:
    weather is never a model input, and game-time actuals are never shown."""
    from nflsim.weather import latest_forecast
    return latest_forecast(game_id)


@st.cache_resource
def _loaded_refresh() -> dict:
    """Which data refresh the cached models were built from (shared by all sessions)."""
    return {}


def _sync_with_refresh():
    """A refresh run outside the app (cron, CLI) rewrites the data files; drop the
    cached models so every session picks the new inputs up on its next run."""
    from nflsim.refresh import last_refresh
    lr = last_refresh()
    stamp = lr.get("finished_at") if lr else None
    held = _loaded_refresh()
    if "finished_at" not in held:
        held["finished_at"] = stamp            # first run: the models load from current files
    elif stamp != held["finished_at"]:
        for f_ in (context, names, simulated, all_props_priced, model_uncertainty, snapshots):
            f_.clear()
        held["finished_at"] = stamp


_sync_with_refresh()

# ── sidebar ──────────────────────────────────────────────────────────────────
lines, props = snapshots()
ctx = context()
glist = A.game_list(lines, props, ctx.games)
best  = best_config()

with st.sidebar:
    st.markdown("## 🏈 NFL Sim")
    if glist.empty:
        st.error("No saved odds snapshots. Pull lines with the odds_feed CLI first.")
        st.stop()

    gi = st.selectbox("Select game", range(len(glist)),
                      format_func=lambda i: glist.loc[i, "label"], label_visibility="collapsed")
    grow = glist.loc[gi]
    game_id = grow["game_id"]

    if st.button("↻  Reload odds", width="stretch"):
        snapshots.clear(); st.rerun()

    if st.button("⟳  Refresh injuries & data", width="stretch",
                 help="Downloads the current season from nflverse (injury reports, depth charts, "
                      "rosters, stats; rebuilt nightly) and rebuilds the model inputs. 1–3 min."):
        import os, subprocess, sys
        env = dict(os.environ)
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src") + os.pathsep + env.get("PYTHONPATH", "")
        with st.spinner("Refreshing data (download + rebuild, 1–3 min)…"):
            pr_ = subprocess.run([sys.executable, "-m", "nflsim.refresh"], capture_output=True,
                                 text=True, env=env, timeout=1800)
        if pr_.returncode == 0:
            for f_ in (context, names, simulated, all_props_priced, model_uncertainty, snapshots):
                f_.clear()
            st.session_state["refresh_msg"] = (pr_.stdout.strip().splitlines() or ["done"])[-1]
            st.rerun()
        else:
            st.error("Refresh failed; the previous data is still in use.")
            st.code((pr_.stderr or pr_.stdout)[-2000:])
    if "refresh_msg" in st.session_state:
        st.success(st.session_state.pop("refresh_msg").replace("[refresh] ", "Refreshed: "))
    from nflsim.refresh import last_refresh
    _lr = last_refresh()
    st.caption("Data last refreshed: "
               + (pd.Timestamp(_lr["finished_at"]).strftime("%b %d %H:%M UTC") if _lr else "never (this app)"))

    with st.expander("⚙  Simulation settings"):
        modes  = ["independent", "market_anchored"]
        mode   = st.selectbox("Mode", modes, index=modes.index(best.get("mode", "independent")))
        qbx    = st.toggle("QB early exits", value=best.get("qb_exits", "on") == "on")
        n_sims = st.select_slider("Simulations", [2000, 5000, 10000, 20000, 50000], value=10000)
        seed   = st.number_input("Seed", 0, 10**6, 0, label_visibility="visible")
        settlement = st.selectbox("Push settlement", ["reduce", "void_parlay", "push_loses"])
        B = st.slider("Bootstrap refits", 0, 20, 10)
    st.caption("Pass shock: **off** (failed keep test).")


# ── run simulation once per game/settings combo ───────────────────────────────
game_obj = simulated(game_id, n_sims, mode, qbx, int(seed))
sim       = game_obj.sim
away_team = grow["away_team"]
home_team = grow["home_team"]
home_wp   = sim.home_win_prob()
away_wp   = 1.0 - home_wp
wx        = _weather_row(game_id)


# ── game header ───────────────────────────────────────────────────────────────
_gts = pd.Timestamp(grow["gameday"])
gday = f"{_gts.strftime('%a %b')} {_gts.day}, {_gts.year}"

gmtime = str(grow.get("gametime") or "").strip()
_st = ctx.games.loc[ctx.games["game_id"] == game_id, "stadium"]
venue_name = str(_st.iloc[0]) if len(_st) and isinstance(_st.iloc[0], str) else ""

wx_html = ""
if wx:
    if wx.get("status") == "indoor":
        wx_html = '<span class="wx" title="info only, not a model input">🏟 Indoor</span>'
    elif wx.get("temp_f") is not None and not pd.isna(wx["temp_f"]):
        t, w, pp = wx["temp_f"], wx.get("wind_mph", 0), wx.get("precip_prob", 0)
        tc = "wx-cold" if t < 40 else ("wx-hot" if t > 80 else "")
        wc = "wx-wind" if w > 15 else ""
        wx_html = (f'<span class="wx" title="forecast, info only, not a model input">'
                   f'<span class="{tc}">🌡 {t:.0f}°F</span>'
                   f'  <span class="{wc}">💨 {w:.0f} mph</span>'
                   + (f'  🌧 {pp:.0f}%' if pp and pp >= 20 else "")
                   + " · forecast</span>")

final_str = ""
if grow.get("played") and not pd.isna(grow.get("label_home_score", float("nan"))):
    final_str = f' &nbsp;·&nbsp; <span style="color:#4ade80;font-weight:700">FINAL {int(grow.label_away_score)}–{int(grow.label_home_score)}</span>'

# Built as one line on purpose: Markdown ends an HTML block at a blank line, and an
# empty {final_str}/{wx_html} left a blank line that turned the rest into a code block.
_meta = f"{gday}{(' · ' + gmtime) if gmtime else ''}{(' · ' + venue_name) if venue_name else ''}"
st.markdown(
    '<div class="gh">'
    '<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px">'
    f'<div><span class="gh-team">{away_team}</span><span class="gh-at">@</span>'
    f'<span class="gh-team">{home_team}</span>{final_str}</div>'
    f'<div style="text-align:right"><div class="gh-meta">{_meta}</div>{wx_html}</div>'
    '</div></div>',
    unsafe_allow_html=True)


# ── injury report freshness (every tab) ──────────────────────────────────────
if not grow["played"]:
    _ir = A.injury_report_status(int(grow["season"]), int(grow["week"]), (away_team, home_team))
    _dl = f" (injury data downloaded {_ir['downloaded_at']:%b %d %H:%M} UTC)" if _ir["downloaded_at"] is not None else ""
    if _ir["level"] == "none":
        st.warning(f"**Injury report not loaded for week {int(grow['week'])}{_dl}: every player is assumed "
                   "healthy.** The model's injury inputs are zero and both starting QBs play. Final reports "
                   "usually come out two days before the game; then use **Refresh injuries & data** in the "
                   "sidebar.")
    elif _ir["level"] == "partial":
        _no = [t for t, v in _ir["teams"].items() if v["statuses"] == 0]
        st.info(f"Injury report partly loaded{_dl}: no game statuses (Questionable / Doubtful / Out) yet for "
                f"{', '.join(_no)}. That is normal before the final report (or if the team lists none). "
                "Refresh after the final report.")
    if _ir["stale"]:
        st.warning("Newer injury data has been downloaded than the model inputs were built from. "
                   "Use **Refresh injuries & data** in the sidebar (or `python -m nflsim.refresh --no-download`).")


# ── tabs ──────────────────────────────────────────────────────────────────────
TAB_GAME, TAB_PROPS, TAB_PARLAY, TAB_BETS, TAB_RES = st.tabs(
    ["📊  Game", "📋  Props", "🎯  Parlay Builder", "💰  My Bets", "🔬  Research"]
)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — GAME OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with TAB_GAME:
    # ── win probability ──
    st.markdown("#### Win Probability")
    cA, cB, cC = st.columns([2, 6, 2])
    with cA:
        st.metric(away_team, f"{away_wp*100:.1f}%",
                  delta=f"{fmt_american(O.fair_odds(away_wp)['american'])}" if 0 < away_wp < 1 else None,
                  delta_color="off", delta_arrow="off")
    with cB:
        pct = int(round(home_wp * 100))
        bar_html = (
            f'<div style="display:flex;border-radius:8px;overflow:hidden;height:38px;margin:8px 0">'
            f'<div style="width:{100-pct}%;background:{AWAY_C};display:flex;align-items:center;'
            f'justify-content:center;font-weight:700;font-size:14px;color:white">{away_team}</div>'
            f'<div style="width:{pct}%;background:{HOME_C};display:flex;align-items:center;'
            f'justify-content:center;font-weight:700;font-size:14px;color:white">{home_team}</div>'
            f'</div>'
        )
        st.markdown(bar_html, unsafe_allow_html=True)
    with cC:
        st.metric(home_team, f"{home_wp*100:.1f}%",
                  delta=f"{fmt_american(O.fair_odds(home_wp)['american'])}" if 0 < home_wp < 1 else None,
                  delta_color="off", delta_arrow="off")

    # ── market comparison ──
    st.markdown("#### Key Markets  <span class='gh-meta'>Model vs book closing line</span>",
                unsafe_allow_html=True)
    board_snap = A.market_board_all(game_id, lines, props, home_team, away_team)
    gl = board_snap[(board_snap["group"] == "Game lines") & ~board_snap["alternate"].fillna(False)].copy()
    # `side` holds the book's outcome name ("Seattle Seahawks"); the team abbreviation
    # lives on the parsed leg, so key spread/moneyline lookups on that.
    gl["side"] = [l.side if l is not None else s for l, s in zip(gl["leg"], gl["side"])]

    def _mkt_row(label, sim_val, mkt_val, sim_disp, mkt_disp, edge_disp, edge_good):
        c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
        c1.markdown(f"**{label}**")
        c2.markdown(f"<span class='odd'>{sim_disp}</span>", unsafe_allow_html=True)
        c3.markdown(f"<span class='odd'>{mkt_disp}</span>", unsafe_allow_html=True)
        css = "ev-g" if edge_good else ("ev-r" if edge_good is False else "ev-n")
        c4.markdown(f"<span class='{css}'>{edge_disp}</span>", unsafe_allow_html=True)

    _h, _s1, _s2, _s3 = st.columns([3, 2, 2, 2])
    _h.markdown("<span class='gh-meta'>Market</span>", unsafe_allow_html=True)
    _s1.markdown("<span class='gh-meta'>Model</span>", unsafe_allow_html=True)
    _s2.markdown("<span class='gh-meta'>Book line</span>", unsafe_allow_html=True)
    _s3.markdown("<span class='gh-meta'>Edge</span>", unsafe_allow_html=True)

    sim_margin = float(sim.margin.mean())
    sim_total  = float(sim.total.mean())

    # Spread
    spread_rows = gl[gl["market"] == "Spread"]
    mkt_spread = None
    if not spread_rows.empty:
        h_sp = spread_rows[spread_rows["side"] == home_team]
        mkt_spread = float(h_sp["point"].iloc[0]) if not h_sp.empty else None
    # Book spreads are quoted as a handicap (home favored by 6.5 → -6.5), so the model's
    # equivalent home spread is -margin. Edge > 0 means the model likes the home side.
    sim_spread = -sim_margin
    sp_edge = (mkt_spread - sim_spread) if mkt_spread is not None else None
    _mkt_row("Spread (home)", sim_spread, mkt_spread,
             f"{sim_spread:+.1f}", f"{mkt_spread:+.1f}" if mkt_spread is not None else "n/a",
             f"{sp_edge:+.1f} pts" if sp_edge is not None else "—",
             abs(sp_edge) > 0.5 if sp_edge is not None else None)

    # Total
    total_rows = gl[gl["market"] == "Total"]
    mkt_total = None
    if not total_rows.empty:
        ov = total_rows[total_rows["side"].str.lower() == "over"]
        mkt_total = float(ov["point"].iloc[0]) if not ov.empty else None
    tot_edge = (sim_total - mkt_total) if mkt_total is not None else None
    _mkt_row("Total (O/U)", sim_total, mkt_total,
             f"{sim_total:.1f}", f"{mkt_total:.1f}" if mkt_total is not None else "n/a",
             f"{tot_edge:+.1f} pts" if tot_edge is not None else "—",
             abs(tot_edge) > 0.5 if tot_edge is not None else None)

    # Moneyline
    ml_rows = gl[gl["market"] == "Moneyline"]
    for side_, wp_ in ((away_team, away_wp), (home_team, home_wp)):
        mkt_ml_row = ml_rows[ml_rows["side"] == side_]
        if not mkt_ml_row.empty:
            mkt_ml = float(mkt_ml_row["price"].iloc[0])
            mkt_p  = 1.0 / float(O.american_to_decimal(mkt_ml))
            fair_a = O.fair_odds(wp_)["american"] if 0 < wp_ < 1 else np.nan
            ml_ev  = O.expected_value(wp_, float(O.american_to_decimal(mkt_ml)))["roi"]
            _mkt_row(f"ML {side_}", wp_, mkt_p,
                     fmt_american(fair_a), f"{mkt_ml:+.0f}",
                     f"{ml_ev:+.3f} EV", ml_ev > 0)

    st.divider()

    # ── score distributions ──
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Margin Distribution")
        st.altair_chart(margin_chart(sim.margin, away_team, home_team), width="stretch")
    with c2:
        st.markdown("#### Score Distribution")
        st.altair_chart(scores_chart(sim.home_score, sim.away_score, home_team, away_team),
                        width="stretch")

    # ── score summary ──
    st.markdown("#### Score Summary")
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Sim total",        f"{sim_total:.1f}")
    s2.metric(f"{home_team} avg", f"{sim.home_score.mean():.1f}")
    s3.metric(f"{away_team} avg", f"{sim.away_score.mean():.1f}")
    s4.metric("OT rate",          f"{sim.overtime.mean()*100:.1f}%")
    s5.metric("Avg drives",       f"{sim.n_drives.mean():.1f}")

    # ── QB and weather context ──
    with st.expander("QB & game context"):
        gf_row = game_obj.feature_row
        nm = names()
        c1, c2 = st.columns(2)
        with c1:
            h_qb_id  = gf_row.get("home_qb_id", "?")
            a_qb_id  = gf_row.get("away_qb_id", "?")
            h_qb_name = nm.get(h_qb_id, h_qb_id)
            a_qb_name = nm.get(a_qb_id, a_qb_id)
            st.markdown(f"**{home_team} QB:** {h_qb_name}  "
                        f"<span class='gh-meta'>({gf_row.get('home_qb_source','?')})</span>",
                        unsafe_allow_html=True)
            st.markdown(f"**{away_team} QB:** {a_qb_name}  "
                        f"<span class='gh-meta'>({gf_row.get('away_qb_source','?')})</span>",
                        unsafe_allow_html=True)
        with c2:
            from nflsim.weather import describe
            st.markdown(describe(wx))
            if venue_name:
                st.markdown(f"**Venue:** {venue_name}")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — PROPS
# ═══════════════════════════════════════════════════════════════════════════════
with TAB_PROPS:
    df_all = all_props_priced(game_id, n_sims, mode, qbx, int(seed), settlement)

    if df_all.empty:
        st.info("No priceable markets saved for this game yet.")
    else:
        # ── filter controls ──
        fc1, fc2, fc3, fc4 = st.columns([2, 2, 2, 2])
        with fc1:
            teams_f = st.multiselect("Team", [away_team, home_team],
                                     default=[away_team, home_team], label_visibility="collapsed",
                                     placeholder="All teams")
        with fc2:
            mkts = sorted(df_all["market"].dropna().unique())
            mkt_f = st.multiselect("Market", mkts, default=mkts,
                                   label_visibility="collapsed", placeholder="All markets")
        with fc3:
            min_edge = st.slider("Min |edge|", 0, 20, 0, 1,
                                 help="Filter to props where |model − market| ≥ this many %",
                                 format="%d%%", label_visibility="collapsed")
        with fc4:
            show_alt = st.toggle("Alternates", value=False)
            gl_only  = st.toggle("Game lines only", value=False)

        d = df_all.copy()
        if not show_alt:
            d = d[~d["alternate"].fillna(False)]
        if gl_only:
            d = d[d["group"] == "Game lines"]
        else:
            # Filter player props by team. Labels start with the player's name, not the
            # team, so map player_id → team from the simulated rosters.
            pteam = {pid: tp.team for tp in game_obj.players.teams.values() for pid in tp.ids}
            is_game_line = d["group"] == "Game lines"
            is_team_prop = d["player_id"].map(pteam).isin(teams_f)
            d = d[is_game_line | is_team_prop]
        d = d[d["market"].isin(mkt_f)]
        d = d[d["edge"].abs() >= min_edge / 100]
        d = d.sort_values("edge", ascending=False)

        if d.empty:
            st.info("No markets match the current filters.")
        else:
            # ── summary pills ──
            pos_ev = int((d["edge"] > 0.01).sum())
            neg_ev = int((d["edge"] < -0.01).sum())
            avg_e  = float(d["edge"].mean())
            st.markdown(
                f'<span class="ev-g">▲ {pos_ev} positive edge</span>&nbsp;&nbsp;'
                f'<span class="ev-r">▼ {neg_ev} negative edge</span>&nbsp;&nbsp;'
                f'<span class="ev-n">avg edge {avg_e:+.1%}</span>',
                unsafe_allow_html=True)

            # ── chart ──
            st.altair_chart(props_chart(d.head(60)), width="stretch")
            st.caption("Bar = model win prob · Gold tick = market implied · "
                       "Green = model above market (+edge) · Red = below market · Grey = within 1%")

            # ── table ──
            with st.expander("Full table", expanded=False):
                disp = d[["label", "p_win", "market_p", "edge", "book_odds", "fair_american", "p_push"]].copy()
                disp.columns = ["Market", "Sim %", "Mkt %", "Edge", "Book odds", "Fair odds", "P(push)"]
                st.dataframe(
                    disp.style.format({
                        "Sim %": "{:.1%}", "Mkt %": "{:.1%}",
                        "Edge": "{:+.1%}", "Book odds": "{:+.0f}",
                        "Fair odds": lambda x: fmt_american(x),
                        "P(push)": "{:.3f}",
                    }).map(_style_ev, subset=["Edge"]),
                    hide_index=True, width="stretch",
                )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — PARLAY BUILDER (sportsbook layout: category bar, market tables, sticky slip)
# ═══════════════════════════════════════════════════════════════════════════════
SLIP_KEY = f"slip|{game_id}"          # list of row ids, in the order they were added
LEGMAP_KEY = f"legmap|{game_id}"      # row id -> (Leg, label, price), refreshed every run


def _toggle_leg(rid: str):
    """Add or remove a leg. Adding one that conflicts with a leg already in the
    slip (opposite side of the same market and player) swaps the old one out."""
    sel = st.session_state.setdefault(SLIP_KEY, [])
    legmap = st.session_state.get(LEGMAP_KEY, {})
    if rid in sel:
        sel.remove(rid)
        return
    if rid not in legmap:
        return
    leg, label, _ = legmap[rid]
    out = [r for r in sel if r in legmap and A.legs_conflict(legmap[r][0], leg)]
    for r in out:
        sel.remove(r)
    sel.append(rid)
    if out:
        st.session_state["pb_notice"] = (f"Swapped out {', '.join(legmap[r][1] for r in out)} "
                                         f"for {label}")


def _clear_slip():
    st.session_state[SLIP_KEY] = []


def _price_button(r, text: str, view: str, help_: str | None = None):
    """One clickable price cell. Selected cells use the primary style."""
    on = r["rid"] in st.session_state.get(SLIP_KEY, [])
    st.button(text, key=f"pb_{view}|{r['rid']}", type="primary" if on else "secondary",
              on_click=_toggle_leg, args=(r["rid"],), disabled=not r["priceable"],
              help=help_ if r["priceable"] else r["reason"], width="stretch")


def _fmt_line(r) -> str:
    mk = str(r["market_key"])
    if mk.startswith("h2h"):
        return f"{r['price']:+.0f}"
    if "spreads" in mk:
        return f"{float(r['point']):+g}   {r['price']:+.0f}"
    if "totals" in mk:
        return f"{str(r['side'])[0].upper()} {float(r['point']):g}   {r['price']:+.0f}"
    return f"{r['price']:+.0f}"


def _game_line_grid(b: pd.DataFrame, view: str, show_alt: bool):
    """2 x 3 sportsbook grid (Spread / Total / Moneyline), main lines only, with
    a 'Show alt lines' expander under each column."""
    gl = b[b["category"] == "Game Lines"]
    if gl.empty:
        return
    cols = [("Spread", ("spreads", "alternate_spreads")), ("Total", ("totals", "alternate_totals")),
            ("Moneyline", ("h2h",))]
    hdr = st.columns([1.1, 2, 2, 2])
    for c, (name, _) in zip(hdr[1:], cols):
        c.markdown(f"<div class='pb-colhead'>{name}</div>", unsafe_allow_html=True)
    sides = [(away_team, "over"), (home_team, "under")]
    for team, tside in sides:
        rc = st.columns([1.1, 2, 2, 2], vertical_alignment="center")
        rc[0].markdown(f"<div class='pb-team'>{team}</div>", unsafe_allow_html=True)
        for c, (name, keys) in zip(rc[1:], cols):
            x = gl[gl["market_key"].isin(keys) & gl["main"]]
            x = x[x["side"].str.lower() == tside] if name == "Total" else x[x["team"] == team]
            with c:
                if x.empty:
                    st.markdown("<div class='pb-empty'>—</div>", unsafe_allow_html=True)
                else:
                    _price_button(x.iloc[0], _fmt_line(x.iloc[0]), view)
    if not show_alt:
        return
    ac = st.columns([1.1, 2, 2, 2])
    for c, (name, keys) in zip(ac[1:], cols):
        alts = gl[gl["market_key"].isin(keys) & ~gl["main"]]
        if alts.empty:
            continue
        with c, st.expander(f"Show alt lines ({len(alts)})"):
            for _, r in alts.sort_values(["point", "side"]).iterrows():
                who = r["team"] if r["team"] else ""
                _price_button(r, f"{who} {_fmt_line(r)}".strip(), view)


def _line_rows(x: pd.DataFrame, model_p: dict) -> list[dict]:
    """Collapse a market's rows into table lines: one per (player, point), with
    Over/Under (or a single Yes) cell."""
    out = []
    pk = x["player_id"].where(x["player_id"].notna(), x["group"])
    for (_, pt), y in x.groupby([pk, x["point"].fillna(-1.0)], sort=False):
        f = y.iloc[0]
        cell = {s: y[y["side"] == s].iloc[0] for s in ("over", "under", "yes", "no")
                if (y["side"] == s).any()}
        main_side = cell.get("over", cell.get("yes"))
        mp = model_p.get(main_side["rid"]) if main_side is not None else None
        out.append({"player": f["player"], "team": f["team"] or "—",
                    "line": None if pd.isna(f["point"]) else float(f["point"]),
                    "cells": cell, "model_p": mp,
                    "price": max(float(c["price"]) for c in cell.values()),
                    "priceable": bool(y["priceable"].any())})
    return out


def _market_table(name: str, x: pd.DataFrame, model_p: dict, view: str, sort_by: str):
    rows = _line_rows(x, model_p)
    if not rows:
        return
    single = all(set(r["cells"]) <= {"yes", "no"} for r in rows)
    if sort_by == "Name":
        rows.sort(key=lambda r: (r["player"], r["line"] or 0))
    elif sort_by == "Odds":
        rows.sort(key=lambda r: -r["price"])
    else:
        rows.sort(key=lambda r: -(r["model_p"] if r["model_p"] is not None else -1))
    st.markdown(f"<div class='pb-mkt'>{name} <span class='pb-n'>{len(rows)}</span></div>",
                unsafe_allow_html=True)
    w = [3, 0.9, 1.6, 1.2] if single else [3, 0.9, 0.9, 1.4, 1.4, 1.2]
    h = st.columns(w)
    heads = ["Player", "Team", "Yes", "Model %"] if single else \
        ["Player", "Team", "Line", "Over", "Under", "Model % (over)"]
    for c, t in zip(h, heads):
        c.markdown(f"<div class='pb-th'>{t}</div>", unsafe_allow_html=True)
    for r in rows:
        c = st.columns(w, vertical_alignment="center")
        c[0].markdown(f"<div class='pb-td pb-player'>{r['player']}</div>", unsafe_allow_html=True)
        c[1].markdown(f"<div class='pb-td'>{r['team']}</div>", unsafe_allow_html=True)
        cells = ["yes"] if single else ["over", "under"]
        if not single:
            ln = "" if r["line"] is None else f"{r['line']:g}"
            c[2].markdown(f"<div class='pb-td pb-num'>{ln}</div>", unsafe_allow_html=True)
        for cc, s in zip(c[(2 if single else 3):], cells):
            with cc:
                if s in r["cells"]:
                    _price_button(r["cells"][s], f"{r['cells'][s]['price']:+.0f}", view)
                else:
                    st.markdown("<div class='pb-empty'>—</div>", unsafe_allow_html=True)
        mp = r["model_p"]
        c[-1].markdown(f"<div class='pb-td pb-num'>{'—' if mp is None else f'{mp:.0%}'}</div>",
                       unsafe_allow_html=True)


# Section order inside a tab (Popular shows passing, then receiving, then TD scorers).
MARKET_ORDER = ["player_pass_yds", "player_pass_tds", "player_pass_completions", "player_pass_attempts",
                "player_pass_interceptions", "player_pass_longest_completion",
                "player_rush_yds", "player_rush_attempts", "player_rush_longest",
                "player_reception_yds", "player_receptions", "player_reception_longest",
                "player_anytime_td", "player_1st_td", "player_last_td", "player_tds_over"]


def _mkt_name(m) -> str:
    """Display name of a market: 'anytime td' -> 'Anytime TD', 'passing tds' -> 'Passing TDs'."""
    return " ".join({"td": "TD", "tds": "TDs"}.get(w, w.capitalize()) for w in str(m).split())


def _by_player(x: pd.DataFrame, model_p: dict, view: str, priceable_only: bool):
    """Secondary view: every market of one player together (the old accordion)."""
    sel = set(st.session_state.get(SLIP_KEY, []))
    for player, y in x.groupby("player", sort=True):
        n_ok = int(y["priceable"].sum())
        if priceable_only and n_ok == 0:
            continue
        team = y["team"].dropna().iloc[0] if y["team"].notna().any() else ""
        lab = f"{player}  ·  {team}  ({n_ok} priceable)" if team else f"{player}  ({n_ok} priceable)"
        with st.expander(lab, expanded=bool(n_ok and y["rid"].isin(sel).any())):
            for mk, z in y.groupby("market", sort=True):
                _market_table(_mkt_name(mk), z, model_p, f"{view}|{player}", "Model %")


with TAB_PARLAY:
    board_raw = A.market_board_all(game_id, lines, props, home_team, away_team, show_book=False)

    if board_raw.empty:
        st.warning("No pre-kickoff snapshot for this game.")
    else:
        pteam = {pid: tp.team for tp in game_obj.players.teams.values() for pid in tp.ids}
        ppos = {pid: pos for tp in game_obj.players.teams.values()
                for pid, pos in zip(tp.ids, tp.position)}
        bd = A.prepare_board(board_raw, pteam, ppos)
        priced = all_props_priced(game_id, n_sims, mode, qbx, int(seed), settlement)
        model_p = dict(zip(priced["rid"], priced["p_win"])) if len(priced) else {}
        st.session_state[LEGMAP_KEY] = {r.rid: (r.leg, r.label, float(r.price))
                                        for r in bd.itertuples() if r.priceable}
        st.session_state["pb_game"] = game_id
        slip = st.session_state.setdefault(SLIP_KEY, [])
        slip[:] = [r for r in slip if r in st.session_state[LEGMAP_KEY]]   # drop legs no longer offered
        if "pb_notice" in st.session_state:
            st.toast(st.session_state.pop("pb_notice"), icon="🔁")

        # ── header: odds age + compact game-line summary ──
        snap_time = pd.Timestamp(bd["snapshot_time"].min())
        age_h = (pd.Timestamp.now(tz="UTC") - snap_time).total_seconds() / 3600
        gm = bd[(bd["category"] == "Game Lines") & bd["main"]]

        def _summ():
            parts = []
            sp = gm[(gm["market_key"] == "spreads") & (gm["point"] < 0)]
            if len(sp):
                parts.append(f"{sp.iloc[0]['team']} {float(sp.iloc[0]['point']):+g}")
            to = gm[gm["market_key"] == "totals"]
            if len(to):
                parts.append(f"O/U {float(to.iloc[0]['point']):g}")
            ml = gm[gm["market_key"] == "h2h"]
            if len(ml):
                parts.append("ML " + " / ".join(f"{t} {p:+.0f}" for t, p in zip(ml["team"], ml["price"])))
            return "  ·  ".join(parts)
        st.markdown(
            f"<div class='pb-summary'><b>{_summ()}</b>"
            f"<span class='gh-meta'>  ·  odds as of {snap_time:%b %d %H:%M} UTC"
            + (f" ({age_h:.1f}h old)" if not grow["played"] else " · game played") + "</span></div>",
            unsafe_allow_html=True)
        if not grow["played"] and age_h > 6:
            st.warning("Snapshot older than 6 hours — prices may have moved.")
        unk = A.unknown_market_keys()
        if unk:
            st.caption("Unmapped market keys (shown under Other): " + ", ".join(sorted(unk)))

        main_col, slip_col = st.columns([3, 1.35], gap="medium")

        with main_col:
            # ── filters (widget keys persist across tabs and reruns) ──
            f1, f2, f3 = st.columns([2.2, 1.6, 2.4])
            search = f1.text_input("Search", key="pb_search", placeholder="🔍  Player or market",
                                   label_visibility="collapsed")
            team_f = f2.segmented_control("Team", ["All", "Away", "Home"], key="pb_team", default="All",
                                          format_func=lambda v: {"All": "All", "Away": away_team,
                                                                 "Home": home_team}[v],
                                          label_visibility="collapsed") or "All"
            pos_f = f3.pills("Position", ["QB", "RB", "WR", "TE", "K", "DEF"], selection_mode="multi",
                             key="pb_pos", label_visibility="collapsed")
            t1, t2, t3, t4 = st.columns(4)
            priceable_only = t1.toggle("Priceable only", value=True, key="pb_priceable")
            main_only = t2.toggle("Main lines only", value=True, key="pb_main")
            selected_only = t3.toggle("Selected", value=False, key="pb_selected")
            by_player = t4.toggle("By player", value=False, key="pb_byplayer")

            v = bd.copy()
            if priceable_only:
                v = v[v["priceable"]]
            if main_only:
                v = v[v["main"] | (v["category"] == "Game Lines")]   # game-line alts live in the expanders
            if selected_only:
                v = v[v["rid"].isin(slip)]
            if team_f != "All":
                tm = away_team if team_f == "Away" else home_team
                v = v[(v["team"] == tm) | (v["market_key"].isin(["totals", "alternate_totals"]))]
            if pos_f:
                v = v[v["position"].isin(pos_f) | (v["category"] == "Game Lines")]
            if search.strip():
                q = search.strip().lower()
                v = v[v["player"].str.lower().str.contains(q, regex=False)
                      | v["market"].str.lower().str.contains(q, regex=False)
                      | v["category"].str.lower().str.contains(q, regex=False)]

            # ── category bar: tabs with no priceable market are hidden ──
            pop_ids = A.popular_rids(bd, model_p)
            has = {c: bool(bd.loc[bd["category"] == c, "priceable"].any()) for c in A.CATEGORIES}
            tabs = ([A.POPULAR] if pop_ids else []) + [c for c in A.CATEGORIES if has[c]] \
                + ([A.OTHER] if (bd["category"] == A.OTHER).any() else [])
            sel_set = set(slip)

            def _tab_label(c):
                n = len(sel_set & set(pop_ids if c == A.POPULAR else bd.loc[bd["category"] == c, "rid"]))
                return f"{c}  •{n}" if n else c
            ck = f"pb_cat|{game_id}"
            if st.session_state.get(ck) not in tabs:
                st.session_state[ck] = tabs[0]
            cat = st.segmented_control("Category", tabs, key=ck, format_func=_tab_label,
                                       label_visibility="collapsed") or tabs[0]

            view = v[v["rid"].isin(pop_ids)] if cat == A.POPULAR else v[v["category"] == cat]
            sort_by = "Model %"
            if cat not in ("Game Lines",) and not by_player:
                sort_by = st.radio("Sort", ["Model %", "Name", "Odds"], horizontal=True,
                                   key="pb_sort", label_visibility="collapsed")

            with st.container(key="pb_content"):
                gl_view = view[view["category"] == "Game Lines"]
                if len(gl_view) and cat in (A.POPULAR, "Game Lines"):
                    _game_line_grid(gl_view, cat, show_alt=cat == "Game Lines")
                props_view = view[view["category"] != "Game Lines"]
                if props_view.empty and gl_view.empty:
                    st.info("Nothing matches the current filters.")
                elif by_player and len(props_view):
                    _by_player(props_view, model_p, cat, priceable_only)
                else:
                    order = {k: i for i, k in enumerate(MARKET_ORDER)}
                    for mk, x in sorted(props_view.groupby("market_key", sort=False),
                                        key=lambda kv: (order.get(str(kv[0]).removesuffix("_alternate"), 999),
                                                        str(kv[0]))):
                        _market_table(_mkt_name(x["market"].iloc[0]), x, model_p, cat, sort_by)

        # ── sticky bet slip ──
        with slip_col, st.container(key="pb_slip"):
            chosen = [st.session_state[LEGMAP_KEY][r] for r in slip]
            sh1, sh2 = st.columns([3, 1.4])
            sh1.markdown(f"<div class='pb-sliphead'>Bet Slip <span class='pb-n'>{len(chosen)}</span></div>",
                         unsafe_allow_html=True)
            sh2.button("Clear", key="pb_clear", on_click=_clear_slip, disabled=not chosen, width="stretch")
            if not chosen:
                st.markdown("<div class='card'><span class='gh-meta'>Click a price to add a leg.</span></div>",
                            unsafe_allow_html=True)
            else:
                with st.container(key="pb_sliplegs"):
                    for rid, (leg, lab, pr) in zip(slip, chosen):
                        a, b_, c_ = st.columns([5, 1.6, 1.1], vertical_alignment="center")
                        a.markdown(f"<div class='pb-slipleg'>{lab}</div>", unsafe_allow_html=True)
                        b_.markdown(f"<span class='odd'>{pr:+.0f}</span>", unsafe_allow_html=True)
                        c_.button(":material/close:", key=f"pb_rm|{rid}", help="Remove leg", on_click=_toggle_leg, args=(rid,))

                legs = [replace(l, label=lab) for l, lab, _ in chosen]
                leg_odds = [float(p) for _, _, p in chosen]
                book_dec = float(np.prod([float(O.american_to_decimal(p)) for p in leg_odds]))

                sgp_txt = st.text_input("Book's SGP price", placeholder="Book's SGP price, e.g. +450",
                                        key="pb_sgp", label_visibility="collapsed")
                sgp = None
                if sgp_txt.strip():
                    try:
                        sgp = float(sgp_txt.replace("+", ""))
                        O.american_to_decimal(sgp)
                    except ValueError:
                        st.error("Enter American odds like +450 or −120.")
                        sgp = None

                # Re-priced on every change of legs (same Leg objects and evaluate call as before).
                from nflsim.parlay import evaluate as _eval
                g = simulated(game_id, n_sims, mode, qbx, int(seed))
                lk = tuple((l.market, l.side, l.line, l.player_id) for l in legs)
                mu = None
                if B > 0 and st.session_state.get("pb_boot") == (game_id, lk):
                    mu = model_uncertainty(game_id, lk, legs, B, 2000, mode, qbx, int(seed) + 1)
                res = _eval(g, legs, settlement, leg_odds, sgp, mu)
                j = res.joint
                m1, m2 = st.columns(2)
                m1.metric("Book odds (legs)", fmt_american(float(O.decimal_to_american(book_dec)))
                          if len(legs) > 1 else f"{leg_odds[0]:+.0f}")
                m2.metric("Sim hit %", f"{j['p']:.1%}", help=f"{j['K']:,} / {j['N']:,} sims")
                m3, m4 = st.columns(2)
                m3.metric("Fair odds", fmt_american(res.fair["american"]) if res.fair else "n/a")
                m4.metric("If independent", f"{res.independence_benchmark:.1%}")
                st.caption(f"95% CI {j['ci95'][0]:.1%}–{j['ci95'][1]:.1%}  ·  MC SE {j['mc_se']:.4f}")
                if sgp is not None and res.ev:
                    st.metric("Expected ROI / unit at your SGP price", f"{res.ev['roi']:+.3f}",
                              delta=f"SE {res.ev['mc_se']:.3f}", delta_color="off")

                pairs = A.qb_receiver_pairs(legs, g.players.teams)
                if pairs:
                    st.warning("⚠️ QB + his own WR/TE: the joint % is likely understated "
                               "(fair odds too long). Details under Assumptions.")

                with st.expander("Leg breakdown"):
                    rows_leg = []
                    for l, r, p in zip(legs, res.leg_rates, leg_odds):
                        dec = float(O.american_to_decimal(p))
                        ev = O.expected_value(r["p_win"], dec, r["p_push"] + r["p_void"])["roi"]
                        fair = O.fair_odds(r["p_win_given_decided"])["american"] \
                            if 0 < r["p_win_given_decided"] < 1 else np.nan
                        rows_leg.append({"Leg": l.label, "Sim %": r["p_win"], "Push %": r["p_push"],
                                         "Fair": fmt_american(fair), "Book": f"{p:+.0f}", "Leg EV": ev})
                    st.dataframe(pd.DataFrame(rows_leg).style.format(
                        {"Sim %": "{:.1%}", "Push %": "{:.3f}", "Leg EV": "{:+.3f}"}
                    ).map(_style_ev, subset=["Leg EV"]), hide_index=True, width="stretch")

                if len(legs) > 1:
                    with st.expander("Leg correlation matrix"):
                        C = pd.DataFrame(res.corr, index=[l.label for l in legs],
                                         columns=[f"L{i+1}" for i in range(len(legs))])
                        st.dataframe(C.style.format("{:+.2f}", na_rep="–").map(_style_corr),
                                     width="stretch")

                with st.expander("Model uncertainty"):
                    st.write(f"Monte Carlo SE: **{j['mc_se']:.4f}** (shrinks with more sims)")
                    if mu:
                        st.write(f"Bootstrap ({mu['B']} refits): sd **{mu['model_sd']:.4f}**, "
                                 f"5–95% [{mu['q05']:.4f}, {mu['q95']:.4f}] · "
                                 "**does not shrink with more sims**")
                    elif B > 0:
                        if st.button(f"Run {B} bootstrap refits (slow)", key="pb_bootbtn"):
                            st.session_state["pb_boot"] = (game_id, lk)
                            st.rerun()
                    else:
                        st.caption("Bootstrap refits are set to 0 in Simulation settings.")

                if st.button("Save to My Bets", key="pb_save", width="stretch"):
                    A.log_parlay({
                        "logged_at": datetime.now(timezone.utc).isoformat(),
                        "game_id": game_id,
                        "game": f"{away_team} @ {home_team}",
                        "book": "pooled", "legs": [A.leg_to_dict(l) for l in legs],
                        "leg_odds": leg_odds, "parlay_odds": sgp, "settlement": settlement,
                        "mode": mode, "qb_exits": qbx, "n_sims": n_sims,
                        "p_joint": j["p"], "ci95": j["ci95"],
                        "p_indep": res.independence_benchmark,
                        "fair_american": res.fair["american"] if res.fair else None,
                        "ev_roi": res.ev["roi"] if res.ev and sgp else None,
                        "qb_receiver_warning": bool(pairs), "result": None,
                    })
                    st.success("Saved!")

                if grow["played"]:
                    gr = A.grade_parlay_actual(legs, game_id, leg_odds, sgp, settlement)
                    if gr:
                        st.markdown(f"**Actual result** ({gr['final']}): **{gr['status']}**  ·  "
                                    + ", ".join(f"{l.label} → {x}" for l, x in zip(legs, gr["legs"])))

                with st.expander("Assumptions"):
                    if pairs:
                        st.write("— " + A.QB_WR_WARNING + "  Pairs: " +
                                 "; ".join(f"{q.label} + {r.label}" for q, r in pairs))
                    for m_ in res.missing:
                        st.write("— " + m_)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — MY BETS
# ═══════════════════════════════════════════════════════════════════════════════
with TAB_BETS:
    if st.button("Grade finished games", width="content"):
        A.grade_log(); st.success("Graded all logged parlays with official results.")

    log = A.load_log()
    if not log:
        st.info("No bets logged yet. Build a parlay and hit 'Save to My Bets'.")
    else:
        rows = []
        for e in log:
            r = e.get("result") or {}
            pay = r.get("payout_per_unit")
            rows.append({
                "logged": e["logged_at"][:16], "game": e["game"], "book": e["book"],
                "legs": " + ".join(d.get("label") or d["market"] for d in e["legs"]),
                "SGP": fmt_american(e.get("parlay_odds")),
                "P(win)": e["p_joint"],
                "Fair": fmt_american(e.get("fair_american")),
                "EV": e.get("ev_roi"),
                "warn": "⚠️" if e.get("qb_receiver_warning") else "",
                "status": r.get("status", "pending"),
                "profit/unit": None if pay is None else pay - 1,
            })
        df = pd.DataFrame(rows)
        done = df[df["profit/unit"].notna()].copy()

        # ── summary metrics ──
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total bets", len(df))
        if len(done):
            wins  = int((done["profit/unit"] > 0).sum())
            pnl   = float(done["profit/unit"].sum())
            avg_e = float(df["EV"].dropna().mean()) if df["EV"].notna().any() else float("nan")
            m2.metric("Win rate", f"{wins/len(done)*100:.0f}%  ({wins}/{len(done)})")
            m3.metric("P&L (flat 1u)", f"{pnl:+.2f}u")
            if np.isfinite(avg_e):
                m4.metric("Avg exp. ROI", f"{avg_e:+.3f}")
        else:
            m2.metric("Settled", "0")

        # ── P&L chart ──
        if len(done) >= 2:
            done2 = done.copy()
            done2["logged"] = pd.to_datetime(done2["logged"])
            st.altair_chart(pnl_chart(done2), width="stretch")

        # ── bet table ──
        st.markdown("##### Bet history")
        display = df.copy()
        display["status_badge"] = display["status"].apply(_badge)
        st.dataframe(
            display[["logged", "game", "legs", "SGP", "P(win)", "Fair", "EV",
                      "warn", "status", "profit/unit"]].style.format({
                "P(win)": "{:.3f}", "EV": lambda x: f"{x:+.3f}" if pd.notna(x) else "—",
                "profit/unit": lambda x: f"{x:+.2f}" if pd.notna(x) else "—",
            }).apply(lambda col: [
                "color: #4ade80" if v == "win" else ("color: #f87171" if v == "loss" else "")
                for v in df["status"]], subset=["status"]
            ),
            hide_index=True, width="stretch",
        )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RESEARCH (game report + backtest)
# ═══════════════════════════════════════════════════════════════════════════════
with TAB_RES:
    res_tab1, res_tab2 = st.tabs(["Game Report", "Backtest"])

    # ── game report (tail scanner) ──────────────────────────────────────────
    with res_tab1:
        from nflsim import gamereport as GR
        from nflsim import tails as TL

        GREY = "color: #475569"

        def _greyed(df_: pd.DataFrame, mask: pd.Series, fmt: dict | None = None):
            def _style(row):
                return [GREY if mask.loc[row.name] else "" for _ in row]
            return df_.style.apply(_style, axis=1).format(fmt or {}, na_rep="")

        trep = TL.load_report()
        if trep is None:
            st.warning("No game-report backtest yet — run `python -m nflsim.tails backtest`.")
        else:
            kt = trep["keep_test"]
            (st.success if kt["overall"] == "PASS" else st.error)(
                f"Backtest keep test: **{kt['overall']}**  ·  "
                + ", ".join(f"{k} {v}" for k, v in kt["a_calibration_by_level"].items()))

        saved = GR.saved_reports()
        bc1, bc2 = st.columns([3, 2])
        with bc2:
            if st.button(f"Build report for {away_team} @ {home_team}",
                         help="~30 s — 10k sims + 10 bootstrap refits"):
                with st.spinner("Simulating…"):
                    cfg_ = TL.load_config()
                    base_ = TL.Baseline(TL.load_actuals(), context().player_games, context().roles,
                                        cfg_["thresholds"], cfg_)
                    GR.export(GR.build(context(), base_, cfg_, game_id, names=names(), rep=trep, verbose=False))
                saved = GR.saved_reports()

        if not saved:
            st.write("No saved reports.")
        else:
            with bc1:
                rid = st.selectbox("Report", saved,
                                   index=saved.index(game_id) if game_id in saved else 0)
            R = GR.load(rid)
            m = R["meta"]

            st.markdown(f"**{m['matchup']}** · {m['n_sims']:,} sims · "
                        f"{m['bootstrap']} bootstrap refits")

            st.markdown("#### Win probabilities & score distribution")
            tp_ = R["team_probs"]
            td_ = R["team_dist"]
            c1, c2 = st.columns([2, 3])
            c1.dataframe(pd.DataFrame({"Outcome": tp_["outcome"],
                                       "Sim %": tp_["p"].map(_pct),
                                       "MC 95%": [_rng(a, b) for a, b in zip(tp_["mc_lo"], tp_["mc_hi"])]}),
                         hide_index=True, width="stretch")
            c2.dataframe(td_.rename(columns={"p10": "10th%", "p25": "25th%", "p50": "Median",
                                              "p75": "75th%", "p90": "90th%"}).round(1),
                         hide_index=True, width="stretch")

            st.markdown("#### Players")
            thr, sts = R["player_thresholds"], R["player_stats"]
            f1, f2, f3 = st.columns(3)
            teams_r = f1.multiselect("Team", [m["away"], m["home"]], default=[m["away"], m["home"]])
            stat_opts = [s for s in TL.STAT_COLS if s in set(thr["stat"])]
            stats_r = f2.multiselect("Stat", stat_opts, default=stat_opts,
                                     format_func=TL.STAT_LABELS.get)
            sort_r = f3.selectbox("Sort by", ["lift", "hit %"])
            d_r = thr[thr["team"].isin(teams_r) & thr["stat"].isin(stats_r)]
            if sort_r == "lift":
                d_r = d_r.sort_values("lift", ascending=False)
            else:
                d_r = d_r.sort_values("p_sim", ascending=False)
            view_r = pd.DataFrame({
                "Player": d_r["name"], "Team": d_r["team"],
                "Outcome": [f"{TL.STAT_LABELS[s]} ≥ {t}" for s, t in zip(d_r["stat"], d_r["at_least"])],
                "Sim %": 100 * d_r["p_sim"],
                "Market %": 100 * d_r["p_market"].astype(float),
                "Lift": 100 * d_r["lift"],
                "Trust": d_r["trust"],
            }).reset_index(drop=True)
            bad_r = ~view_r["Trust"].eq("trusted")
            st.dataframe(_greyed(view_r, bad_r,
                                  {"Sim %": "{:.1f}", "Market %": "{:.1f}", "Lift": "{:+.1f}"}),
                         hide_index=True, width="stretch", height=400)
            st.caption(f"Greyed = not trusted by backtest. {len(view_r):,} outcomes shown.")

    # ── backtest ─────────────────────────────────────────────────────────────
    with res_tab2:
        CONFIGS = [("independent", "on", ""), ("independent", "off", "_noexits"),
                   ("market_anchored", "on", "_anchored"), ("market_anchored", "off", "_anchored_noexits")]

        wf = PROCESSED / "wf_report.json"
        if wf.exists():
            e_ = json.loads(wf.read_text())["evaluation"]
            st.markdown("**Game model — walk-forward 2021 → latest (independent)**")
            wp_e = e_["wp"]
            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Brier (model)", f"{wp_e.get('model_sim', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('model_sim'), dict) else "n/a")
            mc2.metric("Brier (ELO)",   f"{wp_e.get('elo', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('elo'), dict) else "n/a")
            mc3.metric("Brier (market)",f"{wp_e.get('market_close', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('market_close'), dict) else "n/a")
            mc4.metric("Brier (home)",  f"{wp_e.get('home_baseline', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('home_baseline'), dict) else "n/a")
            st.altair_chart(calib_chart(
                [{"bucket": k, **v} for k, v in e_["model_calibration"].items()],
                names=("model win probability", "")
            ), width="stretch")

        reps = {}
        for m_, q_, sx_ in CONFIGS:
            p_ = PROCESSED / f"prop_wf_report{sx_}.json"
            if p_.exists():
                reps[f"{m_} / exits {q_}"] = json.loads(p_.read_text())

        if reps:
            st.markdown("**Prop walk-forward configs**")
            cmp_ = pd.DataFrame([{
                "Config": k, "Props n": r["props_overall"]["n"],
                "Props Brier": r["props_overall"]["brier"],
                "Props log-loss": r["props_overall"]["log_loss"],
                "SGP Brier": r["sgp_overall"]["joint"]["brier"],
                "SGP ll (K/N)": r["sgp_overall"]["joint"]["log_loss"],
                "SGP ll (indep)": r["sgp_overall"]["independence"]["log_loss"],
            } for k, r in reps.items()])
            st.dataframe(_highlight_min_cols(cmp_, ["Props Brier", "Props log-loss", "SGP Brier"]),
                         hide_index=True, width="stretch")

            best_key = f"{best.get('mode','independent')} / exits {best.get('qb_exits','on')}"
            cfg_sel = st.selectbox("Config detail", list(reps),
                                   index=list(reps).index(best_key) if best_key in reps else 0)
            r_sel = reps[cfg_sel]
            mk_sel = st.selectbox("Market", sorted(r_sel["props_by_market"]))
            x_sel = r_sel["props_by_market"][mk_sel]
            xc1, xc2 = st.columns([3, 2])
            with xc1:
                st.altair_chart(calib_chart(x_sel["calibration"], names=(mk_sel, "")),
                                width="stretch")
            with xc2:
                st.markdown(f"n = **{x_sel['n']:,}** · Brier **{x_sel['brier']:.4f}** · "
                            f"log-loss **{x_sel['log_loss']:.4f}**")
                st.dataframe(pd.DataFrame(x_sel["calibration"]).round(4),
                             hide_index=True, width="stretch")
