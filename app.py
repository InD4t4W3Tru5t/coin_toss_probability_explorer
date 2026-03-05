"""
Coin Toss & Probability Explorer
=================================
Entry point — wires sidebar navigation to individual pages in src/.
"""

import streamlit as st

st.set_page_config(
    page_title="Coin Toss & Probability",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .hero {
        background: linear-gradient(135deg, #1a1200, #3d2e00, #6b5000);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .hero h1 { color: #f4c430; font-size: 2.6rem; margin: 0; }
    .hero p  { color: #ffe98a; font-size: 1.1rem; margin-top: .5rem; }

    .coin-heads {
        background: radial-gradient(circle, #f4c430, #b8860b);
        border-radius: 50%; width: 120px; height: 120px;
        display: flex; align-items: center; justify-content: center;
        font-size: 3rem; margin: auto;
        box-shadow: 0 0 24px #f4c43088;
    }
    .coin-tails {
        background: radial-gradient(circle, #aaaaaa, #555555);
        border-radius: 50%; width: 120px; height: 120px;
        display: flex; align-items: center; justify-content: center;
        font-size: 3rem; margin: auto;
        box-shadow: 0 0 24px #ffffff44;
    }

    div[data-testid="metric-container"] {
        background: #1e2130;
        border: 1px solid #3d3200;
        border-radius: 12px;
        padding: .8rem;
    }
    [data-testid="stSidebar"] { background: #0d1117; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.markdown("## 🪙 Probability Explorer")
st.sidebar.markdown("---")

PAGES = {
    "🏠 Introduction":          "src.page_intro",
    "🪙 Flip the Coin":         "src.page_flip",
    "📈 Law of Large Numbers":  "src.page_lln",
    "🔔 Binomial Distribution": "src.page_binomial",
    "🧠 Bayesian Updater":      "src.page_bayesian",
    "🔥 Streak Analyser":       "src.page_streaks",
}

selection = st.sidebar.radio("Navigate", list(PAGES.keys()))
st.sidebar.markdown("---")
st.sidebar.info(
    "Concepts covered:\n"
    "Law of Large Numbers · Central Limit Theorem · "
    "Binomial Distribution · Bayesian Inference · "
    "Streak / Gambler's Fallacy"
)

import importlib
importlib.import_module(PAGES[selection]).render()
