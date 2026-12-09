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
from nflsim import site_odds as SO
from nflsim import site_results as SR
from nflsim import site_v22 as V22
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


# ── redesign: type, hero, slate, take cards, motion ─────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600;700;800&display=swap');
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp li, .stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp h5 { font-family: 'Inter', sans-serif; }
.stAppDeployButton { display:none; }
.block-container { padding-top: 3.2rem !important; }

/* brand bar */
.brand { display:flex; align-items:baseline; gap:14px; margin:0 0 6px; }
.brand-title { font-family:'Bebas Neue', sans-serif; font-size:44px; line-height:1; letter-spacing:2px;
  background:linear-gradient(90deg,#f8fafc 0%,#60a5fa 35%,#4ade80 65%,#f8fafc 100%);
  background-size:250% auto; -webkit-background-clip:text; background-clip:text; color:transparent;
  animation: shine 7s linear infinite; }
.brand-sub { color:#64748b; font-size:13px; font-weight:600; text-transform:uppercase; letter-spacing:1.5px; }
@keyframes shine { to { background-position: 250% center; } }

/* slate: one card per game */
.st-key-slate [data-testid="stHorizontalBlock"] { flex-wrap:wrap !important; gap:8px !important; }
.st-key-slate [data-testid="stColumn"] { flex:1 1 150px !important; min-width:150px !important; max-width:200px; }
.st-key-slate button { min-height:66px; border-radius:12px; border:1px solid #1e2d44;
  transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease; }
.st-key-slate button:hover { transform: translateY(-2px); box-shadow:0 8px 20px rgba(0,0,0,.45); }
.st-key-slate button p { white-space:pre-line; line-height:1.3; font-size:12px; color:#cbd5e1; }
.st-key-slate button p strong { font-family:'Bebas Neue',sans-serif; font-size:23px; font-weight:400;
  letter-spacing:1px; color:#f8fafc; }
@media (max-width: 640px) {
  .st-key-slate [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; overflow-x:auto; padding-bottom:6px; }
  .st-key-slate [data-testid="stColumn"] { flex:0 0 140px !important; }
}

/* hero matchup banner */
.hero { position:relative; overflow:hidden; border-radius:18px; padding:22px 26px 16px; margin:8px 0 12px;
  border:1px solid #1e2d44; background:#0f1520; animation: rise .45s ease-out both; }
.hero::before { content:""; position:absolute; inset:0; opacity:.55;
  background: radial-gradient(ellipse at 0% 50%, var(--ac) 0%, transparent 55%),
              radial-gradient(ellipse at 100% 50%, var(--hc) 0%, transparent 55%); }
.hero::after { content:""; position:absolute; inset:0; opacity:.035;      /* yard lines */
  background: repeating-linear-gradient(90deg, #fff 0 1px, transparent 1px 10%); }
.hero > * { position:relative; z-index:1; }
.hero-row { display:flex; align-items:center; justify-content:space-between; gap:12px; }
.hero-team { min-width:0; }
.hero-team.home { text-align:right; }
.hero-abbr { font-family:'Bebas Neue',sans-serif; font-size:64px; line-height:.9; letter-spacing:2px; color:#fff;
  text-shadow:0 4px 18px rgba(0,0,0,.6); }
.hero-name { font-size:14px; font-weight:700; color:#e2e8f0; }
.hero-rec { font-size:12px; color:#94a3b8; font-weight:600; margin-top:2px; }
.hero-mid { text-align:center; }
.hero-proj { font-family:'Bebas Neue',sans-serif; font-size:52px; line-height:1; color:#f8fafc; letter-spacing:1px; }
.hero-proj span { color:#64748b; padding:0 10px; }
.hero-tag { display:inline-block; font-size:11px; font-weight:800; letter-spacing:1.2px; text-transform:uppercase;
  color:#0b1220; background:#e2e8f0; border-radius:6px; padding:2px 8px; margin-bottom:6px; }
.hero-tag.final { background:#4ade80; }
.hero-sub { font-size:11px; color:#94a3b8; text-transform:uppercase; letter-spacing:1.2px; margin-top:4px; }
.wp { display:flex; height:30px; border-radius:15px; overflow:hidden; margin:16px 0 10px;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.08); }
.wp > div { display:flex; align-items:center; font-weight:800; font-size:13px; color:#fff;
  text-shadow:0 1px 3px rgba(0,0,0,.6); animation: grow .9s cubic-bezier(.2,.8,.2,1) both; }
.wp-a { background:linear-gradient(90deg, var(--ac), color-mix(in srgb, var(--ac) 70%, #fff)); padding-left:12px;
  transform-origin:left; }
.wp-h { background:linear-gradient(90deg, color-mix(in srgb, var(--hc) 70%, #fff), var(--hc)); justify-content:flex-end;
  padding-right:12px; transform-origin:right; }
@keyframes grow { from { transform:scaleX(0); } to { transform:scaleX(1); } }
@keyframes rise { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:none; } }
.hero-chips { display:flex; flex-wrap:wrap; gap:6px; }
.chip { display:inline-flex; align-items:center; gap:5px; background:rgba(15,21,32,.75); border:1px solid #23324a;
  border-radius:999px; padding:3px 10px; font-size:12px; color:#cbd5e1; font-weight:600; }
.chip.live { color:#fbbf24; border-color:#5b4a1a; }
.chip.live::before { content:""; width:7px; height:7px; border-radius:50%; background:#fbbf24;
  animation: pulse 1.6s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity:1; transform:scale(1); } 50% { opacity:.35; transform:scale(.7); } }
@media (max-width: 640px) {
  .hero { padding:16px 14px 12px; }
  .hero-abbr { font-size:40px; } .hero-proj { font-size:34px; } .hero-name { display:none; }
}

/* the model's take cards */
.take { background:linear-gradient(180deg,#141b27,#10151f); border:1px solid #1e2d44; border-radius:14px;
  padding:14px 16px; height:100%; transition: transform .15s ease, border-color .15s ease; animation: rise .5s ease-out both; }
.take:hover { transform: translateY(-2px); border-color:#2c4266; }
.take-h { font-size:11px; font-weight:800; letter-spacing:1.4px; text-transform:uppercase; color:#64748b; }
.take-vs { display:flex; justify-content:space-between; gap:8px; margin:8px 0 10px; }
.take-vs div { flex:1; }
.take-lbl { font-size:11px; color:#64748b; font-weight:600; }
.take-val { font-family:'Bebas Neue',sans-serif; font-size:28px; letter-spacing:.5px; color:#f8fafc; line-height:1.05; }
.verdict { display:inline-block; border-radius:8px; padding:4px 10px; font-size:13px; font-weight:700; }
.v-none { background:#1a2333; color:#94a3b8; }
.v-lean { background:#2a2410; color:#fbbf24; }
.v-strong { background:#2b1410; color:#fb923c; box-shadow:0 0 18px rgba(251,146,60,.25); }
.v-na { background:#1a2333; color:#64748b; }

/* section headings */
.sec { font-family:'Bebas Neue',sans-serif; font-size:26px; letter-spacing:1px; color:#f1f5f9; margin:18px 0 6px; }
.sec small { font-family:'Inter',sans-serif; font-size:12px; color:#64748b; letter-spacing:0; margin-left:8px; font-weight:600; }

/* prop edge cards */
.edge { border-radius:14px; padding:12px 14px; border:1px solid #1e2d44; background:#121a26; height:100%;
  transition: transform .15s ease; animation: rise .5s ease-out both; }
.edge:hover { transform: translateY(-2px); }
.edge.up { border-left:4px solid #4ade80; } .edge.down { border-left:4px solid #f87171; }
.edge-name { font-weight:800; color:#f8fafc; font-size:14px; }
.edge-mkt { color:#94a3b8; font-size:12px; margin-bottom:6px; }
.edge-num { font-family:'Bebas Neue',sans-serif; font-size:30px; line-height:1; }
.edge.up .edge-num { color:#4ade80; } .edge.down .edge-num { color:#f87171; }
.edge-foot { font-size:12px; color:#94a3b8; margin-top:4px; }

/* metric tiles + buttons + tabs */
[data-testid="stMetric"] { transition: transform .15s ease, border-color .15s ease; }
[data-testid="stMetric"]:hover { transform: translateY(-2px); border-color:#2c4266 !important; }
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] * {
  font-family:'Bebas Neue',sans-serif !important; letter-spacing:.5px; font-size:34px; }
.stButton button { transition: transform .12s ease, box-shadow .12s ease, background .12s ease; }
.stButton button:active { transform: scale(.97); }
.stTabs [data-baseweb="tab"] { font-size:14px; }
.stTabs [aria-selected="true"] { border-bottom: 3px solid #4ade80 !important; }
[data-testid="stAlert"] { border-radius:12px; }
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


def _hist_df(h: dict, key: str) -> pd.DataFrame:
    """Saved histograms ({series: {bin start: count}}, bins of 3) -> rows for a bar chart."""
    rows = [{key: s, "lo": int(b), "hi": int(b) + 3, "n": int(n)} for s, d in h.items() for b, n in d.items()]
    return pd.DataFrame(rows, columns=[key, "lo", "hi", "n"])


def margin_chart(hist: dict, away: str, home: str, home_c: str = HOME_C,
                 away_c: str = AWAY_C) -> alt.Chart:
    # Pre-binned by the server job (bins of 3, coloured by winner), stacked.
    df = _hist_df(hist, "winner")
    base = alt.Chart(df).encode(
        x=alt.X("lo:Q", title="Margin  (home − away)"), x2="hi:Q",
        y=alt.Y("sum(n):Q", title="Simulations", stack=True),
        color=alt.Color("winner:N", scale=alt.Scale(domain=[home, away, "Tie"],
                                                     range=[home_c, away_c, NEUT_C]),
                        legend=alt.Legend(title=None, orient="top-left")),
        tooltip=["winner:N", alt.Tooltip("lo:Q", title="from"), alt.Tooltip("hi:Q", title="to (excl.)"),
                 alt.Tooltip("sum(n):Q", title="simulations")],
    )
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(
        color="#475569", strokeDash=[4, 3], strokeWidth=1
    ).encode(x="x:Q")
    return _dc((base.mark_bar(opacity=0.85) + zero).properties(height=200))


def scores_chart(hist: dict, home: str, away: str,
                 home_c: str = HOME_C, away_c: str = AWAY_C) -> alt.Chart:
    df = _hist_df(hist, "team")
    return _dc(
        # Overlaid, not stacked.
        alt.Chart(df).mark_bar(opacity=0.55).encode(
            x=alt.X("lo:Q", title="Score"), x2="hi:Q",
            y=alt.Y("n:Q", title="Simulations", stack=None),
            color=alt.Color("team:N", scale=alt.Scale(domain=[home, away], range=[home_c, away_c]),
                            legend=alt.Legend(title=None, orient="top-left")),
            tooltip=["team:N", alt.Tooltip("lo:Q", title="from"), alt.Tooltip("hi:Q", title="to (excl.)"),
                     alt.Tooltip("n:Q", title="simulations")],
        ).properties(height=200)
    )


def props_chart(df: pd.DataFrame, h: int = 320) -> alt.Chart:
    d = df[["label", "p_win", "book_p", "edge"]].copy()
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
            alt.Tooltip("book_p:Q", title="Book % (no vig)", format=".1%"),
            alt.Tooltip("edge:Q", title="Gap", format="+.1%"),
        ],
    )
    mkt_line = alt.Chart(d).mark_tick(
        color="#f59e0b", thickness=2, size=12
    ).encode(
        y=alt.Y("label:N", sort="-x"),
        x=alt.X("book_p:Q"),
        tooltip=[alt.Tooltip("book_p:Q", title="Book % (no vig)", format=".1%")],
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


@st.cache_data(show_spinner=False, max_entries=256)
def _vl(kind: str, *args, **kw) -> dict:
    """Vega-Lite spec of a chart, built once per input (Altair's schema validation is slow on every run)."""
    f = {"margin": margin_chart, "scores": scores_chart, "props": props_chart, "calib": calib_chart,
         "pnl": pnl_chart}[kind]
    return f(*args, **kw).to_dict()


def show_chart(kind: str, *args, **kw):
    st.vega_lite_chart(spec=_vl(kind, *args, **kw), width="stretch")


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
# The site never simulates and never calls The Odds API. It reads the results the server job
# (python -m nflsim.site_precompute) saved: every game in both Modes at a fixed sim count and seed,
# priced on the configured books' saved odds. STAMP changes whenever the job writes, so every cache
# below picks new results up by itself (no reload button, no restart).
STAMP = SR.manifest_stamp()
SETTLEMENT_DEFAULT = "reduce"


@st.cache_data(show_spinner=False)
def manifest(stamp):
    return SR.load_manifest()


@st.cache_data(show_spinner=False, max_entries=128)
def summary(game_id, mode, stamp):
    return SR.load_summary(game_id, mode)


@st.cache_data(show_spinner=False, max_entries=64)
def priced(game_id, mode, stamp):
    return SR.load_priced(game_id, mode)


@st.cache_data(show_spinner=False, max_entries=64)
def board(game_id, stamp):
    return SR.load_board(game_id)


@st.cache_resource(show_spinner=False, max_entries=8)
def saved_sim(game_id, mode, stamp):
    """Per-simulation results (about 2 MB on disk), loaded only to price a parlay slip."""
    return SR.load_sim(game_id, mode)


@st.cache_data(show_spinner=False, ttl=600)
def games_table():
    return pd.read_parquet(PROCESSED / "games.parquet")


@st.cache_data(show_spinner=False, ttl=3600)
def names():
    from nflsim.pipeline import player_names
    return player_names()


@st.cache_data(show_spinner="Reading stored v2.2 predictions…", max_entries=16, ttl=300)
def v22_priced(game_id, tag, stamp):
    """Mode play_by_play_v2.2: model chances for the saved board (configured books) from the stored v2.2
    run `tag`. Returns (rows like the saved priced tables, markets v2.2 has no number for)."""
    g = V22.game(game_id)
    props_, pctl = V22.player_rows(game_id, tag)
    b = board(game_id, stamp)
    if b.empty:
        return pd.DataFrame(), pd.DataFrame()
    b = b.copy()
    for c in ("p_win", "p_push", "fair_american", "edge"):
        b[c] = np.nan
    none = []
    for i, row in b.iterrows():
        if not (row["offered"] and row["priceable"]):
            continue
        r = V22.leg_prob(row["leg"], g, props_, pctl)
        if r is None:
            if row["modal"]:
                none.append({"Bet": row["label"], "Market": row["market"]})
            continue
        p_win, p_push = r
        pwin_d = p_win / (1 - p_push) if p_push < 1 else p_win
        b.at[i, "p_win"], b.at[i, "p_push"] = p_win, p_push
        b.at[i, "edge"] = p_win - row["book_p"]
        b.at[i, "fair_american"] = O.fair_odds(pwin_d)["american"] if 0 < pwin_d < 1 else np.nan
    return b, pd.DataFrame(none)


@st.cache_data(show_spinner=False, ttl=600, max_entries=64)
def _injury_status(season: int, week: int, teams: tuple) -> dict:
    return A.injury_report_status(season, week, teams)


@st.cache_data(show_spinner=False, ttl=600)
def _tail_report():
    from nflsim import tails as TL
    return TL.load_report()


@st.cache_data(show_spinner=False, ttl=600, max_entries=16)
def _game_report(rid: str):
    from nflsim import gamereport as GR
    return GR.load(rid)


@st.cache_data(show_spinner=False, max_entries=32)
def builder_board(game_id: str, mode: str, stamp) -> pd.DataFrame:
    """Parlay Builder board: offered legs of the configured books, 'main' = their most common line."""
    p, _ = priced(game_id, mode, stamp)
    s = summary(game_id, mode, stamp)
    if p.empty or s is None:
        return pd.DataFrame()
    b = p[p["offered"]].drop(columns=["rid"]).reset_index(drop=True)
    return A.prepare_board(b, s["pteam"], s["ppos"], main=b["modal"].astype(bool) & ~b["alternate"].astype(bool))


@st.cache_data(show_spinner=False, max_entries=32)
def _json_file(path: str, mtime: float):
    return json.loads(Path(path).read_text())


def best_config() -> dict:
    p = PROCESSED / "prop_wf_best.json"
    return json.loads(p.read_text()) if p.exists() else {"mode": "independent", "qb_exits": "on"}


@st.cache_data(show_spinner=False, ttl=600, max_entries=64)
def _weather_row(game_id: str) -> dict | None:
    """Latest saved pre-kickoff forecast (python -m nflsim.weather). Info only:
    weather is never a model input, and game-time actuals are never shown."""
    from nflsim.weather import latest_forecast
    return latest_forecast(game_id)


def _utc(ts) -> str:
    return "" if not ts else f"{pd.Timestamp(ts).tz_convert('UTC'):%b %d %H:%M} UTC"


# ── data + which game is open ────────────────────────────────────────────────
MAN = manifest(STAMP)
BOOKS = MAN.get("books") or SO.books()
BOOKS_TXT = SO.books_text(BOOKS)
ctx_games = games_table()
best = best_config()

if not MAN.get("games"):
    st.error("No saved results yet. The server job (python -m nflsim.site_precompute) has not run.")
    st.stop()

glist = ctx_games[ctx_games["game_id"].isin(MAN["games"])].copy()
glist["played"] = glist["label_home_score"].notna()
glist["kick"] = [A.kickoff_utc(r.gameday, r.gametime) for r in glist.itertuples()]
# Book lines: the most common line of the configured books (saved by the job); home fav = negative.
glist["book_spread"] = [MAN["games"][g].get("lines", {}).get("home_spread") for g in glist["game_id"]]
glist["book_total"] = [MAN["games"][g].get("lines", {}).get("total") for g in glist["game_id"]]
glist[["book_spread", "book_total"]] = glist[["book_spread", "book_total"]].astype(float)


def _spread_txt(home: str, away: str, hs) -> str:
    if hs is None or pd.isna(hs):
        return ""
    return "PK" if hs == 0 else (f"{home} {hs:g}" if hs < 0 else f"{away} {-hs:g}")

glist["_k"] = [k if k is not None else pd.Timestamp(r.gameday, tz="UTC") for k, r in zip(glist["kick"], glist.itertuples())]
weeks = (glist[["season", "week"]].drop_duplicates()
         .sort_values(["season", "week"], ascending=False).itertuples(index=False, name=None))
weeks = list(weeks)


def _default_game(wk) -> str:
    g = glist[(glist["season"] == wk[0]) & (glist["week"] == wk[1])].sort_values("_k")
    up = g[~g["played"]]
    return (up if len(up) else g)["game_id"].iloc[0]


if st.session_state.get("game_id") not in set(glist["game_id"]):
    st.session_state["game_id"] = _default_game(weeks[0])


def _pick_game(gid: str):
    st.session_state["game_id"] = gid


with st.sidebar:
    st.markdown("<div class='brand-title' style='font-size:34px'>NFL SIM</div>"
                "<div class='brand-sub' style='margin-bottom:14px'>Monte Carlo game lab</div>",
                unsafe_allow_html=True)
    modes  = ["independent", "market_anchored", V22.MODE]
    mode   = st.selectbox("Mode", modes, index=modes.index(best.get("mode", "independent")),
                          help="independent: the model's own numbers. market_anchored: shifted so the "
                               "average margin and total match the book line (most common line of "
                               f"{BOOKS_TXT}). "
                               f"{V22.MODE}: the stored forward-track predictions of the play-by-play "
                               "model (market-anchored, frozen before kickoff; not re-run here).")
    IS_V22 = mode == V22.MODE
    with st.expander("⚙  Parlay settings"):
        settlement = st.selectbox("Push settlement", ["reduce", "void_parlay", "push_loses"],
                                  help="How a pushed or void leg is settled in a parlay slip.")
    if IS_V22:
        v22g = V22.game(st.session_state["game_id"])
        n_sims = int(v22g["sims"]) if v22g else 0
        if v22g:
            s_ = V22.stamp(v22g)
            st.caption(f"**{s_['version']}** · {s_['tag']} ({s_['commit']}) · "
                       f"{'frozen' if str(s_['frozen']).lower() == 'true' else 'NOT frozen'}  \n"
                       f"Run: {s_['run']} {s_['run_date']} · {int(s_['sims']):,} sims  \n"
                       f"Information as of: {s_['information_as_of']}")
        st.caption(V22.NOTE)
    else:
        st.caption(f"Every game is simulated on the server {int(MAN.get('n_sims', 0)):,} times per Mode "
                   f"(fixed seed), so every visitor sees the same numbers. QB early exits "
                   f"{'on' if best.get('qb_exits', 'on') == 'on' else 'off'}; pass shock off.")
    st.caption(f"Odds: {BOOKS_TXT} only (saved by the server; no line shopping).  \n"
               f"Model data refreshed: {_utc(MAN.get('data_refreshed_at')) or 'unknown'}")


# ── brand bar + slate ─────────────────────────────────────────────────────────
game_id = st.session_state["game_id"]
grow = glist.set_index("game_id").loc[game_id]
grow = pd.concat([pd.Series({"game_id": game_id}), grow])
cur_wk = (int(grow["season"]), int(grow["week"]))

bL, bR = st.columns([5, 1], vertical_alignment="bottom")
bL.markdown(f"<div class='brand'><span class='brand-title'>NFL SIM</span>"
            f"<span class='brand-sub'>{cur_wk[0]} · Week {cur_wk[1]} slate</span></div>",
            unsafe_allow_html=True)
with bR.popover("How it works", width="stretch"):
    st.markdown(
        "1. **Pick a game** from the slate below.\n"
        "2. **Matchup** shows who the model likes: it plays the game thousands of times, drive by drive.\n"
        "3. **Props** lists every player market with the model's chance next to the book's.\n"
        "4. **Parlay Builder**: click prices to build a slip. The hit chance comes from the same simulated "
        "games, so correlated legs (a QB and his receiver) are priced together.\n\n"
        "Honest note: in backtests the book's closing line has been more accurate than this model. "
        "Treat its leans as a second opinion, not a sure thing.")

if len(weeks) > 1:
    _wl = [f"{w[0]} · Week {w[1]}" for w in weeks]
    _ws = st.segmented_control("Week", _wl, default=_wl[weeks.index(cur_wk)], key="slate_week",
                               label_visibility="collapsed")
    if _ws and _ws != _wl[weeks.index(cur_wk)]:
        st.session_state["game_id"] = _default_game(weeks[_wl.index(_ws)])
        st.rerun()

slate = glist[(glist["season"] == cur_wk[0]) & (glist["week"] == cur_wk[1])].sort_values(["_k", "game_id"])
_card_css = []
with st.container(key="slate"):
    cols = st.columns(len(slate))
    for c, r in zip(cols, slate.itertuples()):
        ac, hc = A.matchup_colors(r.away_team, r.home_team)
        if r.played:
            sub = f"Final {int(r.label_away_score)}–{int(r.label_home_score)}"
        else:
            kt = r.kick.tz_convert("America/New_York") if r.kick is not None else None
            when = (kt.strftime("%a ") + kt.strftime("%I:%M%p").lstrip("0").lower()) if kt is not None else ""
            line = _spread_txt(r.home_team, r.away_team, r.book_spread)
            sub = f"{when}{' · ' + line if line else ''}"
        c.button(f"**{r.away_team} @ {r.home_team}**\n{sub}", key=f"slate_{r.game_id}", width="stretch",
                 type="primary" if r.game_id == game_id else "secondary",
                 on_click=_pick_game, args=(r.game_id,))
        _card_css.append(
            f".st-key-slate_{r.game_id} button {{ background: linear-gradient(115deg, {ac}40 0%, #141b27 42%, "
            f"#141b27 58%, {hc}40 100%) !important; }}")
    _card_css.append(f".st-key-slate_{game_id} button {{ border:1px solid #4ade80 !important; "
                     "box-shadow:0 0 0 1px #4ade80, 0 8px 22px rgba(74,222,128,.18); }")
st.markdown("<style>" + "\n".join(_card_css) + "</style>", unsafe_allow_html=True)


# ── saved results for the open game (no simulation here) ─────────────────────
GM = MAN["games"][game_id]
if IS_V22:
    if v22g is None:
        st.warning(f"No stored v2.2 prediction for {grow['away_team']} @ {grow['home_team']}. The v2.2 forward "
                   "job runs Tuesday / Wednesday and Saturday (first run: week 13 Saturday), so earlier games "
                   "have none and new games appear after its next run. Pick another game, or another Mode.")
        st.stop()
    SUM = None
    v22_props, v22_pctl = V22.player_rows(game_id, v22g["_tag"])
else:
    SUM = summary(game_id, mode, STAMP)
    if SUM is None:
        st.warning(f"No saved {mode} results for {grow['away_team']} @ {grow['home_team']} yet. "
                   "The server job adds them on its next run; pick another game or Mode.")
        st.stop()
    n_sims = int(SUM["n_sims"])
PRICED, PMETA = (pd.DataFrame(), {}) if IS_V22 else priced(game_id, mode, STAMP)
UPDATED = max([t for t in (None if IS_V22 else SUM.get("run_at"), PMETA.get("priced_at")) if t],
              default=None)
away_team = grow["away_team"]
home_team = grow["home_team"]
home_wp   = float(v22g["anc_wp"]) if IS_V22 else float(SUM["home_wp"])
away_wp   = 1.0 - home_wp
wx        = _weather_row(game_id)
AC, HC    = A.matchup_colors(away_team, home_team)      # team accent colours


# ── hero: matchup banner ─────────────────────────────────────────────────────
_gts = pd.Timestamp(grow["gameday"])
gday = f"{_gts.strftime('%a %b')} {_gts.day}"
gmtime = str(grow.get("gametime") or "").strip()
_st = ctx_games.loc[ctx_games["game_id"] == game_id, "stadium"]
venue_name = str(_st.iloc[0]) if len(_st) and isinstance(_st.iloc[0], str) else ""
_kick = grow["kick"]
_kt = _kick.tz_convert("America/New_York") if _kick is not None else None
_when = (f"{gday} · " + _kt.strftime("%I:%M %p").lstrip("0") + " ET") if _kt is not None else gday

wx_chip = ""
if wx:
    if wx.get("status") == "indoor":
        wx_chip = '<span class="chip" title="info only, not a model input">🏟 Indoor</span>'
    elif wx.get("temp_f") is not None and not pd.isna(wx["temp_f"]):
        t, w, pp = wx["temp_f"], wx.get("wind_mph", 0), wx.get("precip_prob", 0)
        wx_chip = (f'<span class="chip" title="forecast, info only, not a model input">🌡 {t:.0f}°F · 💨 {w:.0f} mph'
                   + (f' · 🌧 {pp:.0f}%' if pp and pp >= 20 else "") + "</span>")

played = bool(grow.get("played"))
a_rec = A.team_record(ctx_games, away_team, int(grow["season"]), grow["gameday"])
h_rec = A.team_record(ctx_games, home_team, int(grow["season"]), grow["gameday"])
if IS_V22:
    h_pts = float(v22g["anc_home_pts"]); a_pts = float(v22g["anc_total"]) - h_pts
else:
    a_pts, h_pts = float(SUM["away_pts"]), float(SUM["home_pts"])
if played:
    mid = (f'<div class="hero-tag final">Final</div><div class="hero-proj">{int(grow["label_away_score"])}'
           f'<span>–</span>{int(grow["label_home_score"])}</div>'
           f'<div class="hero-sub">model projected {a_pts:.1f} – {h_pts:.1f}</div>')
    status_chip = ""
else:
    mid = (f'<div class="hero-tag">Projected</div><div class="hero-proj">{a_pts:.1f}<span>–</span>{h_pts:.1f}</div>'
           f'<div class="hero-sub">{n_sims:,} {"stored v2.2 sims" if IS_V22 else "simulated games"}</div>')
    cd = A.countdown(_kick)
    status_chip = f'<span class="chip live">{cd}</span>' if cd else ""
ap = int(round(away_wp * 100)); hp = 100 - ap
_book = _spread_txt(home_team, away_team, grow.get("book_spread"))
if not pd.isna(grow.get("book_total")):
    _book += (" · " if _book else "") + f"O/U {float(grow['book_total']):g}"
# One line on purpose: Markdown ends an HTML block at a blank line.
st.markdown(
    f'<div class="hero" style="--ac:{AC};--hc:{HC}">'
    '<div class="hero-row">'
    f'<div class="hero-team"><div class="hero-abbr">{away_team}</div><div class="hero-name">{A.team_name(away_team)}</div>'
    f'<div class="hero-rec">{a_rec} · away</div></div>'
    f'<div class="hero-mid">{mid}</div>'
    f'<div class="hero-team home"><div class="hero-abbr">{home_team}</div><div class="hero-name">{A.team_name(home_team)}</div>'
    f'<div class="hero-rec">home · {h_rec}</div></div>'
    '</div>'
    f'<div class="wp" title="model win probability"><div class="wp-a" style="width:{ap}%">{away_team} {away_wp:.0%}</div>'
    f'<div class="wp-h" style="width:{hp}%">{home_wp:.0%} {home_team}</div></div>'
    '<div class="hero-chips">'
    f'{status_chip}<span class="chip">📅 {_when}</span>'
    + (f'<span class="chip">📍 {venue_name}</span>' if venue_name else "")
    + wx_chip
    + (f'<span class="chip" title="most common line of {BOOKS_TXT} (latest saved odds)">📈 Book: {_book}</span>' if _book else "")
    + (f'<span class="chip" title="when the server last simulated or re-priced this game">🕒 Updated {_utc(UPDATED)}</span>'
       if UPDATED else "")
    + '</div></div>',
    unsafe_allow_html=True)


# ── injury report freshness (every tab) ──────────────────────────────────────
if not played:
    _ir = _injury_status(int(grow["season"]), int(grow["week"]), (away_team, home_team))
    _dl = f" (data downloaded {_ir['downloaded_at']:%b %d %H:%M} UTC)" if _ir["downloaded_at"] is not None else ""
    if _ir["level"] == "none":
        st.warning(f"🩹 **Injury report not loaded for week {int(grow['week'])}**: everyone is assumed healthy, "
                   f"including both starting QBs{_dl}. Final reports land about two days before kickoff; "
                   "the server picks them up in its daily 11:00 UTC data refresh and re-simulates.")
    elif _ir["level"] == "partial":
        _no = [t for t, v in _ir["teams"].items() if v["statuses"] == 0]
        st.info(f"🩹 Injury report partly loaded{_dl}: no Questionable / Doubtful / Out listings yet for "
                f"{', '.join(_no)}. Normal before the final report (or if nobody is listed).")
    if _ir["stale"]:
        st.warning("🩹 Newer injury data was downloaded than the model is using. "
                   "The server re-simulates after its next data refresh.")


# ── tabs ──────────────────────────────────────────────────────────────────────
# Stateful tabs: only the open tab's code runs on each click (the others are not rendered at all).
# My Bets is hidden: its log is one file shared by every login (backlog: per-user bets).
SHOW_MY_BETS = False
_TABS = (["🏟️  Matchup", "📋  Props"] + ([] if IS_V22 else ["🎯  Parlay Builder"])
         + (["💰  My Bets"] if SHOW_MY_BETS else []) + ["🔬  Research"])
if st.session_state.get("main_tab") not in _TABS:
    st.session_state.pop("main_tab", None)
_tabs = dict(zip(_TABS, st.tabs(_TABS, key="main_tab", on_change="rerun")))
TAB_GAME, TAB_PROPS, TAB_RES = (_tabs[t] for t in ("🏟️  Matchup", "📋  Props", "🔬  Research"))
TAB_BETS = _tabs.get("💰  My Bets") or st.empty()
# v2.2 stores no per-sim results, so no joint parlay pricing: the tab is hidden, not faked
TAB_PARLAY = _tabs.get("🎯  Parlay Builder") or st.empty()


def _open(tab) -> bool:
    return bool(getattr(tab, "open", False))


with TAB_GAME:
    if _open(TAB_GAME):
        # ── the configured books' game lines (most common line; median no-vig moneyline) ──
        _ln = GM.get("lines") or {}
        sim_margin = float(v22g["anc_margin"]) if IS_V22 else float(SUM["margin"])
        sim_total  = float(v22g["anc_total"]) if IS_V22 else float(SUM["total"])
        # Book spreads are quoted as a handicap (home favored by 6.5 → -6.5), so the model's
        # equivalent home spread is -margin.
        sim_spread = -sim_margin
        mkt_spread = _ln.get("home_spread")
        mkt_total = _ln.get("total")
        _mlp = {t: float(p) for t, p in (_ln.get("ml") or {}).items()}
        sp_t = A.spread_take(sim_spread, mkt_spread, home_team, away_team)
        to_t = A.total_take(sim_total, mkt_total)
        ml_t = A.ml_take(home_wp, _mlp.get(home_team), _mlp.get(away_team), home_team, away_team,
                         book_p_home=_ln.get("p_home_ml"))

        def _verdict(t: dict, unit: str) -> str:
            if t["level"] == "na":
                return "<span class='verdict v-na'>No book line saved</span>"
            if t["level"] == "none":
                return "<span class='verdict v-none'>🤝 Agrees with the book</span>"
            e = f"{t['edge']:.1f} pts" if unit == "pts" else f"{t['edge']*100:.0f} pts of win %"
            icon, word = ("🔥", "Strong lean") if t["level"] == "strong" else ("👀", "Lean")
            return f"<span class='verdict v-{t['level']}'>{icon} {word}: {t['pick']} <small>({e})</small></span>"

        def _fav(spread: float) -> str:
            return "Pick'em" if abs(spread) < 0.05 else (f"{home_team} by {-spread:.1f}" if spread < 0
                                                         else f"{away_team} by {spread:.1f}")

        def _take_card(title, model_lbl, model_val, book_lbl, book_val, verdict, delay):
            return (f"<div class='take' style='animation-delay:{delay}s'><div class='take-h'>{title}</div>"
                    f"<div class='take-vs'><div><div class='take-lbl'>{model_lbl}</div><div class='take-val'>{model_val}</div></div>"
                    f"<div><div class='take-lbl'>{book_lbl}</div><div class='take-val'>{book_val}</div></div></div>"
                    f"{verdict}</div>")

        st.markdown("<div class='sec'>The model's take<small>model vs the book's line</small></div>",
                    unsafe_allow_html=True)
        k1, k2, k3 = st.columns(3)
        k1.markdown(_take_card("Spread", "Model", _fav(sim_spread), "Book",
                               (_spread_txt(home_team, away_team, mkt_spread) or "—"),
                               _verdict(sp_t, "pts"), 0.0), unsafe_allow_html=True)
        k2.markdown(_take_card("Total points", "Model", f"{sim_total:.1f}", "Book",
                               f"{mkt_total:g}" if mkt_total is not None else "—",
                               _verdict(to_t, "pts"), 0.08), unsafe_allow_html=True)
        _fav_t = home_team if home_wp >= 0.5 else away_team
        _bp = ml_t.get("book_p_home")
        k3.markdown(_take_card("Moneyline", f"Model · {_fav_t} wins", f"{max(home_wp, away_wp):.0%}",
                               f"Book (no vig) · {_fav_t}",
                               "—" if _bp is None else f"{(_bp if _fav_t == home_team else 1 - _bp):.0%}",
                               _verdict(ml_t, "pct"), 0.16), unsafe_allow_html=True)
        st.caption("Lean = the model differs from the book by 1+ point (spread, total) or 3+ points of win "
                   "probability; strong = 2.5+ points or 7+. In backtests the book's closing line has been more "
                   "accurate than this model, so a lean is a second opinion, not a sure thing.")
        if IS_V22:
            st.caption("v2.2 is anchored to the book's spread and total before it simulates, so its game-line numbers sit close to the book by design; where it disagrees with the book is mostly in Props.")

        with st.expander("Book prices behind these numbers"):
            _b = board(game_id, STAMP)
            _gl = (_b[(_b["group"] == "Game lines") & _b["offered"] & _b["modal"] & ~_b["alternate"]]
                   if len(_b) else _b)

            def _book_row(base, side):
                x = _gl[(_gl["base_key"] == base) & (_gl["sel_side"] == side.lower())] if len(_gl) else _gl
                return x.iloc[0] if len(x) else None
            rows_ = []
            for lbl_, base_, side_, model_ in (
                    (f"Spread {away_team}", "spreads", away_team, f"{sim_spread * -1:+.1f}"),
                    (f"Spread {home_team}", "spreads", home_team, f"{sim_spread:+.1f}"),
                    ("Total over", "totals", "over", f"{sim_total:.1f}"),
                    (f"Moneyline {away_team}", "h2h", away_team,
                     f"{away_wp:.1%} ({fmt_american(O.fair_odds(away_wp)['american']) if 0 < away_wp < 1 else '—'})"),
                    (f"Moneyline {home_team}", "h2h", home_team,
                     f"{home_wp:.1%} ({fmt_american(O.fair_odds(home_wp)['american']) if 0 < home_wp < 1 else '—'})")):
                r_ = _book_row(base_, side_)
                row_ = {"Market": lbl_, "Model": model_,
                        "Book % (no vig, median)": "not offered" if r_ is None else
                        f"{r_['book_p']:.1%} at {'' if pd.isna(r_['point']) else f'{r_['point']:g} '}".strip()}
                for b_ in BOOKS:
                    row_[SO.book_label(b_)] = "—" if r_ is None or not r_.get(f"bk_{b_}") else r_[f"bk_{b_}"]
                rows_.append(row_)
            st.dataframe(pd.DataFrame(rows_), hide_index=True, width="stretch")
            st.caption(f"Each book's own main line and price ({BOOKS_TXT} only). Book % = median of the books' no-vig "
                       "chances at the most common line. Odds as of " + (_utc(GM.get("odds_as_of")) or "—") + ".")

        if not IS_V22:      # per-sim charts and shares: v2.2 stores no per-sim results
            # ── how the games played out ──
            st.markdown(f"<div class='sec'>How {n_sims:,} games played out</div>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Final margin**")
                show_chart("margin", SUM["margin_hist"], away_team, home_team, HC, AC)
            with c2:
                st.markdown("**Points scored**")
                show_chart("scores", SUM["score_hist"], home_team, away_team, HC, AC)

            st.markdown("<div class='sec'>By the numbers</div>", unsafe_allow_html=True)
            s1, s2, s3, s4, s5 = st.columns(5)
            s1.metric("One-score game", f"{SUM['one_score']:.0%}", help="Final margin of 8 points or fewer")
            s2.metric("Blowout (17+)", f"{SUM['blowout']:.0%}")
            s3.metric("Overtime", f"{SUM['overtime']:.1%}")
            if PMETA.get("p_over_book_total") is not None:
                s4.metric(f"Over {PMETA['book_total']:g}", f"{PMETA['p_over_book_total']:.0%}")
            else:
                s4.metric("Total points", f"{sim_total:.1f}")
            s5.metric("Drives per game", f"{SUM['drives']:.1f}")

        # ── QB and weather context ──
        with st.expander("QB & game context"):
            if IS_V22:
                nm = names()
                _qb = {sd: {"id": v22g.get(f"qb1_{sd}"), "source": v22g.get(f"qb_rule_{sd}"),
                            "name": nm.get(v22g.get(f"qb1_{sd}"), v22g.get(f"qb1_{sd}"))} for sd in ("home", "away")}
            else:
                _qb = SUM["qb"]
            c1, c2 = st.columns(2)
            with c1:
                for sd, tm_ in (("home", home_team), ("away", away_team)):
                    st.markdown(f"**{tm_} QB:** {_qb[sd].get('name') or '?'}  "
                                f"<span class='gh-meta'>({_qb[sd].get('source') or '?'})</span>",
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
    if _open(TAB_PROPS):
        if IS_V22:
            df_all, v22_nomodel = v22_priced(game_id, v22g["_tag"], STAMP)
            st.caption(V22.NOTE + " Chances come from the stored v2.2 percentiles of this run.")
        else:
            df_all = PRICED

        if df_all.empty:
            st.info(f"No saved {BOOKS_TXT} odds for this game yet.")
        else:
            # ── filter controls ──
            fc1, fc2, fc3, fc4 = st.columns([2, 2, 2, 2])
            with fc1:
                teams_f = st.multiselect("Teams", [away_team, home_team],
                                         default=[away_team, home_team], placeholder="All teams")
            with fc2:
                mkts = sorted(df_all["market"].dropna().unique())
                mkt_f = st.multiselect("Markets", mkts, default=mkts, placeholder="All markets")
            with fc3:
                min_edge = st.slider("Minimum gap", 0, 20, 0, 1,
                                     help="Only show markets where the model and the book differ by at least "
                                          "this many percentage points",
                                     format="%d pts")
            with fc4:
                show_alt = st.toggle("Other lines", value=False,
                                     help="Also show lines other than the books' most common one (each book's own "
                                          "line where they differ, and alternate lines)")
                gl_only  = st.toggle("Game lines only", value=False)

            # One row per selection at the books' most common line, unless 'Other lines' is on.
            d = df_all[df_all["priceable"] | ~df_all["offered"]].copy()
            if not show_alt:
                d = d[d["modal"] & ~d["alternate"]]
            if gl_only:
                d = d[d["group"] == "Game lines"]
            else:
                # Filter player props by team. Labels start with the player's name, not the
                # team, so map player_id → team from the saved rosters.
                pteam = V22.player_team(v22_props) if IS_V22 else SUM["pteam"]
                is_game_line = d["group"] == "Game lines"
                is_team_prop = d["player_id"].map(pteam).isin(teams_f)
                d = d[is_game_line | is_team_prop | ~d["offered"]]
            d = d[d["market"].isin(mkt_f)]
            if min_edge > 0:
                d = d[d["edge"].abs() >= min_edge / 100]
            d = d.sort_values(["offered", "edge"], ascending=[False, False], na_position="last")
            has_model = d[d["offered"] & d["p_win"].notna()]

            if d.empty:
                st.info("No markets match the current filters.")
            else:
                # ── biggest disagreements with the book ──
                def _edge_cards(x: pd.DataFrame, up: bool):
                    cs = st.columns(3)
                    for i, (c, (_, r)) in enumerate(zip(cs, x.iterrows())):
                        c.markdown(
                            f"<div class='edge {'up' if up else 'down'}' style='animation-delay:{i*0.07:.2f}s'>"
                            f"<div class='edge-name'>{r['label']}</div>"
                            f"<div class='edge-mkt'>{r['market']} · median of {int(r['n_books'])} "
                            f"book{'s' if r['n_books'] != 1 else ''}</div>"
                            f"<div class='edge-num'>{r['edge']*100:+.0f} pts</div>"
                            f"<div class='edge-foot'>model {r['p_win']:.0%} vs book {r['book_p']:.0%}</div></div>",
                            unsafe_allow_html=True)
                # One card per player and market: the other side of the same bet is just its mirror.
                # Low-reliability markets (anytime TD) never get a card, in every Mode, and player props
                # get one only for starters (QB1, RB1, WR1-2, TE1). Cards use the books' most common line only.
                _pslot = (dict(zip(v22_props["player_id"], v22_props["slot"])) if IS_V22 and len(v22_props)
                          else (SUM or {}).get("pslot") if not IS_V22 else {})
                dg = A.gap_card_rows(has_model[has_model["modal"] & ~has_model["alternate"]], _pslot)
                _k = dg["player_id"].fillna(dg["label"]).astype(str) + "|" + dg["market"].astype(str)
                hi = dg.assign(_k=_k)[dg["edge"] > 0.01].sort_values("edge", ascending=False).drop_duplicates("_k")
                if len(hi):
                    st.markdown("<div class='sec'>🔥 Biggest gaps vs the book<small>model's chance minus the "
                                f"books' median no-vig chance ({BOOKS_TXT})</small></div>", unsafe_allow_html=True)
                    _edge_cards(hi.head(3), True)
                    if len(hi) > 3:
                        _edge_cards(hi.iloc[3:6], True)
                st.caption(f"{int((has_model['edge'] > 0.01).sum())} markets above the book, "
                           f"{int((has_model['edge'] < -0.01).sum())} below. Against real book lines the model's prop "
                           "numbers have been overconfident in backtests: big gaps are more often model error "
                           "than value.")

                # ── every market ──
                st.markdown("<div class='sec'>Every market</div>", unsafe_allow_html=True)
                disp = pd.DataFrame({
                    "label": d["label"], "market": d["market"], "p_win": d["p_win"],
                    "book": [("not offered" if not o else
                              f"{p:.1%}" + ("*" if v else "")) for o, p, v in zip(d["offered"], d["book_p"], d["book_p_vig"])],
                    "edge": d["edge"] * 100,
                })
                for b_ in BOOKS:
                    disp[b_] = d[f"bk_{b_}"].fillna("").replace("", "—") if f"bk_{b_}" in d else "—"
                    disp.loc[~d["offered"].to_numpy(), b_] = "—"
                disp["fair_american"] = d["fair_american"].map(fmt_american).where(d["offered"], "")
                disp["note"] = d["market"].map(A.reliability_note)
                if (disp["note"] != "").any():
                    st.caption("⚠️ Anytime TD: low reliability. In backtests the model overrates backups and "
                               "underrates main scorers, so these rows are left out of the gap cards above.")
                st.caption("Gap cards show player props for starters only (QB1, RB1, WR1-2, TE1); backups' props "
                           "are in this table.")
                cc = {
                    "label": st.column_config.TextColumn("Bet", width="large"),
                    "market": st.column_config.TextColumn("Market"),
                    "p_win": st.column_config.ProgressColumn("Model %", format="percent", min_value=0, max_value=1),
                    "book": st.column_config.TextColumn(
                        "Book %", help=f"Median of {BOOKS_TXT}'s no-vig chances at this line. * = at least one book "
                                       "quotes one side only, so its chance still includes the vig."),
                    "edge": st.column_config.NumberColumn("Gap", format="%+.1f pts",
                                                          help="Model % minus Book %"),
                    "fair_american": st.column_config.TextColumn("Model fair odds"),
                    "note": st.column_config.TextColumn("Reliability", width="large"),
                }
                for b_ in BOOKS:
                    cc[b_] = st.column_config.TextColumn(SO.book_label(b_), help=f"{SO.book_label(b_)}'s own main line and price")
                st.dataframe(disp, hide_index=True, width="stretch", height=min(560, 38 + 35 * len(disp)),
                             column_config=cc)
                if (d["book_p_vig"] & d["offered"]).any():
                    st.caption("* one-sided market (no 'No' / 'Under' price at that book): vig included.")
                with st.expander("Chart view"):
                    show_chart("props", has_model.head(60)[["label", "p_win", "book_p", "edge"]].reset_index(drop=True))
                    st.caption("Bar = model win prob · Gold tick = books' median no-vig chance · "
                               "Green = model above the book (+gap) · Red = below · Grey = within 1%")

        if IS_V22 and len(v22_nomodel):
            with st.expander(f"No v2.2 model: {len(v22_nomodel)} markets"):
                st.caption("Markets the stored v2.2 run has no number for (spreads and totals: only averages are "
                           "stored; players outside QB1 / RB1-2 / WR1-3 / TE1; stats v2.2 doesn't simulate). "
                           "Left blank on purpose; switch Mode to see the v1 model's number.")
                st.dataframe(v22_nomodel, hide_index=True, width="stretch")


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
    if _open(TAB_PARLAY):
        # Offered legs of the configured books only; price = median of those books' prices for that exact
        # leg (no best-price line shopping). 'Main' = the books' most common line.
        bd = pd.DataFrame() if IS_V22 else builder_board(game_id, mode, STAMP)

        if IS_V22:
            pass                # Parlay Builder is hidden in the v2.2 Mode (needs per-sim joint results)
        elif bd.empty:
            st.warning(f"No saved pre-kickoff {BOOKS_TXT} odds for this game.")
        else:
            model_p = dict(zip(bd["rid"], bd["p_win"]))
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
                + (f" ({age_h:.1f}h old)" if not grow["played"] else " · game played")
                + f" · prices: median of {BOOKS_TXT} at that line</span></div>",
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

                    # Re-priced on every change of legs, on the server's saved simulations (no new simulation).
                    from nflsim.parlay import evaluate as _eval
                    g = saved_sim(game_id, mode, STAMP)
                    if g is None:
                        st.warning("Saved simulations for this game are missing; the server job adds them on its next run.")
                        st.stop()
                    res = _eval(g, legs, settlement, leg_odds, sgp, None)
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
                        st.write(f"Monte Carlo SE: **{j['mc_se']:.4f}** ({n_sims:,} saved simulations)")
                        st.caption("Model-refit (bootstrap) uncertainty is not computed on the site; it does not "
                                   "shrink with more simulations.")

                    if SHOW_MY_BETS and st.button("Save to My Bets", key="pb_save", width="stretch"):
                        A.log_parlay({
                            "logged_at": datetime.now(timezone.utc).isoformat(),
                            "game_id": game_id,
                            "game": f"{away_team} @ {home_team}",
                            "book": "median of " + BOOKS_TXT, "legs": [A.leg_to_dict(l) for l in legs],
                            "leg_odds": leg_odds, "parlay_odds": sgp, "settlement": settlement,
                            "mode": mode, "qb_exits": best.get("qb_exits", "on") == "on", "n_sims": n_sims,
                            "results_run_at": SUM.get("run_at"),
                            "p_joint": j["p"], "ci95": j["ci95"],
                            "p_indep": res.independence_benchmark,
                            "fair_american": res.fair["american"] if res.fair else None,
                            "ev_roi": res.ev["roi"] if res.ev and sgp else None,
                            "qb_receiver_warning": bool(pairs), "result": None,
                        })
                        st.success("Saved to My Bets!")
                        st.balloons()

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
    if _open(TAB_BETS):
        st.markdown("<div class='sec'>My bets</div>", unsafe_allow_html=True)
        if st.button("✅  Grade finished games", width="content"):
            _before = {e["logged_at"] for e in A.load_log() if (e.get("result") or {}).get("status") == "win"}
            A.grade_log()
            _won = [e for e in A.load_log() if (e.get("result") or {}).get("status") == "win"
                    and e["logged_at"] not in _before]
            if _won:
                st.success(f"🎉 {len(_won)} new winner{'s' if len(_won) > 1 else ''}!")
                st.balloons()
            else:
                st.success("Graded all logged parlays with official results.")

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
                show_chart("pnl", done2)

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
    if _open(TAB_RES):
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

            trep = _tail_report()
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
                st.caption("Reports are built on the server (`python -m nflsim.gamereport build`); "
                           "the site only shows saved ones.")

            if not saved:
                st.write("No saved reports.")
            else:
                with bc1:
                    rid = st.selectbox("Report", saved,
                                       index=saved.index(game_id) if game_id in saved else 0)
                R = _game_report(rid)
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
                e_ = _json_file(str(wf), wf.stat().st_mtime)["evaluation"]
                st.markdown("**Game model — walk-forward 2021 → latest (independent)**")
                wp_e = e_["wp"]
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("Brier (model)", f"{wp_e.get('model_sim', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('model_sim'), dict) else "n/a")
                mc2.metric("Brier (ELO)",   f"{wp_e.get('elo', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('elo'), dict) else "n/a")
                mc3.metric("Brier (market)",f"{wp_e.get('market_close', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('market_close'), dict) else "n/a")
                mc4.metric("Brier (home)",  f"{wp_e.get('home_baseline', {}).get('brier', 'n/a'):.4f}" if isinstance(wp_e.get('home_baseline'), dict) else "n/a")
                show_chart("calib", [{"bucket": k, **v} for k, v in e_["model_calibration"].items()],
                           names=("model win probability", ""))

            reps = {}
            for m_, q_, sx_ in CONFIGS:
                p_ = PROCESSED / f"prop_wf_report{sx_}.json"
                if p_.exists():
                    reps[f"{m_} / exits {q_}"] = _json_file(str(p_), p_.stat().st_mtime)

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
                    show_chart("calib", x_sel["calibration"], names=(mk_sel, ""))
                with xc2:
                    st.markdown(f"n = **{x_sel['n']:,}** · Brier **{x_sel['brier']:.4f}** · "
                                f"log-loss **{x_sel['log_loss']:.4f}**")
                    st.dataframe(pd.DataFrame(x_sel["calibration"]).round(4),
                                 hide_index=True, width="stretch")
