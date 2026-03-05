"""
page_streaks.py  —  Streak analysis + Gambler's Fallacy + Hot-Hand fallacy.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from collections import Counter
from src.utils import flip_coins, longest_streak, streak_lengths, DARK_LAYOUT


def _expected_longest_streak(n, p=0.5, simulations=2000):
    """Monte Carlo estimate of expected longest Heads streak in n flips."""
    return np.mean([longest_streak(flip_coins(n, p, seed=i)) for i in range(simulations)])


def render():
    st.markdown("""
    <div class="hero">
        <h1>🔥 Streak Analyser</h1>
        <p>Explore streaks, the Gambler's Fallacy, and the Hot-Hand illusion.</p>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1.3], gap="large")

    with col_left:
        st.subheader("⚙️ Simulation Settings")
        n_flips = st.slider("Number of flips", 20, 10_000, 500)
        p_heads = st.slider("P(Heads)", 0.1, 0.9, 0.5, 0.01)
        run_btn = st.button("🔥 Analyse Streaks", use_container_width=True, type="primary")

        st.markdown("---")
        st.subheader("🎓 Fallacy Explainers")
        with st.expander("🎰 Gambler's Fallacy"):
            st.write(
                "The mistaken belief that after many Heads, Tails is 'due'. "
                "In reality, each flip is **independent** — past outcomes don't affect future ones. "
                "P(Heads) = p regardless of history."
            )
        with st.expander("🏀 Hot-Hand Fallacy"):
            st.write(
                "The belief that a player on a 'hot streak' is more likely to succeed next. "
                "For a fair coin, streaks are **random artifacts** — the conditional probability "
                "P(H | last was H) = p still."
            )
        with st.expander("📏 Expected Longest Streak"):
            st.write(
                "For n fair coin flips, the expected longest Heads streak ≈ log₂(n). "
                "For n=500: ~log₂(500) ≈ **9**. Seeing a streak of 9 is normal, not magical!"
            )
            st.latex(r"E[	ext{max streak}] pprox \log_2(n)")

    if run_btn or "streak_data" in st.session_state:
        if run_btn:
            flips = flip_coins(n_flips, p_heads)
            st.session_state["streak_data"] = (flips, n_flips, p_heads)

        flips, nf, ph = st.session_state["streak_data"]
        flips = np.array(flips)

        with col_right:
            st.subheader("📊 Flip Sequence")
            # Show last 200 as heatmap
            last = flips[-200:]
            fig = go.Figure(go.Heatmap(
                z=[last],
                colorscale=[[0, "#555"], [1, "#f4c430"]],
                showscale=False, xgap=1,
            ))
            fig.update_layout(
                title=f"Last {len(last)} flips  (Gold=Heads, Grey=Tails)",
                yaxis=dict(showticklabels=False),
                xaxis_title="Flip index",
                height=130, **DARK_LAYOUT,
                margin=dict(l=10,r=10,t=50,b=30),
            )
            st.plotly_chart(fig, use_container_width=True)

        # ── Streak distribution ───────────────────────────────────────────────
        h_streaks = streak_lengths(flips, value=1)
        t_streaks = streak_lengths(flips, value=0)
        max_h = longest_streak(flips, value=1)
        max_t = longest_streak(flips, value=0)
        exp   = _expected_longest_streak(nf, ph, simulations=500)

        st.markdown("---")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Longest Heads Streak", max_h, delta=f"Expected ≈{exp:.1f}")
        m2.metric("Longest Tails Streak", max_t)
        m3.metric("Total Heads Streaks",  len(h_streaks))
        m4.metric("Total Tails Streaks",  len(t_streaks))

        col_h, col_t = st.columns(2)
        for ax, streaks, label, color in [
            (col_h, h_streaks, "Heads 👑", "#f4c430"),
            (col_t, t_streaks, "Tails 🌀", "#aaaaaa"),
        ]:
            cnt = Counter(streaks)
            xs  = sorted(cnt.keys())
            ys  = [cnt[x] for x in xs]
            fig = go.Figure(go.Bar(x=xs, y=ys, marker_color=color,
                                   name=label))
            fig.update_layout(
                title=f"{label} Streak Distribution",
                xaxis_title="Streak Length", yaxis_title="Count",
                height=280, **DARK_LAYOUT,
                margin=dict(l=20,r=10,t=50,b=40),
            )
            ax.plotly_chart(fig, use_container_width=True)

        # ── Conditional probability check ─────────────────────────────────────
        st.subheader("🔍 Conditional Probability (Gambler's Fallacy Check)")
        if len(flips) > 1:
            after_h = flips[1:][flips[:-1] == 1]
            after_t = flips[1:][flips[:-1] == 0]
            p_h_after_h = np.mean(after_h) if len(after_h) > 0 else np.nan
            p_h_after_t = np.mean(after_t) if len(after_t) > 0 else np.nan

            c1, c2, c3 = st.columns(3)
            c1.metric("P(H | prev H)",  f"{p_h_after_h:.3f}", delta=f"{p_h_after_h-ph:+.3f} vs p")
            c2.metric("P(H | prev T)",  f"{p_h_after_t:.3f}", delta=f"{p_h_after_t-ph:+.3f} vs p")
            c3.metric("True P(Heads)",  f"{ph:.3f}")
            st.caption("Both conditional probabilities should be ≈ p. Any difference is just random noise — "
                       "confirming the coin has **no memory**.")
