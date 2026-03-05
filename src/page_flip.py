"""
page_flip.py  —  Interactive single-flip and batch-flip simulator.
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from src.utils import flip_coins, DARK_LAYOUT


def render():
    st.markdown("""
    <div class="hero">
        <h1>🪙 Flip the Coin</h1>
        <p>Single flips, batch runs, and a custom biased coin.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Settings ──────────────────────────────────────────────────────────────
    col_ctrl, col_coin, col_stats = st.columns([1, 1, 1], gap="large")

    with col_ctrl:
        st.subheader("⚙️ Settings")
        p_heads = st.slider("P(Heads) — coin bias", 0.01, 0.99, 0.50, 0.01,
                            help="0.5 = fair coin. Adjust to simulate a biased coin.")
        n_batch = st.slider("Batch size", 1, 10_000, 100)
        seed    = st.number_input("Random seed (0 = random)", 0, 9999, 0)
        use_seed = seed != 0

        single_btn = st.button("🪙 Flip Once",  use_container_width=True, type="primary")
        batch_btn  = st.button(f"⚡ Flip {n_batch}x", use_container_width=True)

    # ── Single flip ───────────────────────────────────────────────────────────
    if single_btn:
        result = flip_coins(1, p_heads, seed=int(seed) if use_seed else None)[0]
        st.session_state["last_flip"] = result
        if "flip_history" not in st.session_state:
            st.session_state["flip_history"] = []
        st.session_state["flip_history"].append(result)

    # ── Batch flip ────────────────────────────────────────────────────────────
    if batch_btn:
        results = flip_coins(n_batch, p_heads, seed=int(seed) if use_seed else None)
        if "flip_history" not in st.session_state:
            st.session_state["flip_history"] = []
        st.session_state["flip_history"].extend(results.tolist())

    with col_coin:
        st.subheader("🎯 Last Flip")
        if "last_flip" in st.session_state:
            lf = st.session_state["last_flip"]
            if lf == 1:
                st.markdown('<div class="coin-heads">👑</div>', unsafe_allow_html=True)
                st.markdown("<h3 style='text-align:center;color:#f4c430'>HEADS</h3>",
                            unsafe_allow_html=True)
            else:
                st.markdown('<div class="coin-tails">🌀</div>', unsafe_allow_html=True)
                st.markdown("<h3 style='text-align:center;color:#aaaaaa'>TAILS</h3>",
                            unsafe_allow_html=True)
        else:
            st.info("Press **Flip Once** to start!")

    with col_stats:
        st.subheader("📊 Session Stats")
        history = st.session_state.get("flip_history", [])
        if history:
            total  = len(history)
            heads  = sum(history)
            tails  = total - heads
            pct_h  = heads / total * 100
            st.metric("Total Flips", total)
            st.metric("Heads 👑",    f"{heads}  ({pct_h:.1f}%)")
            st.metric("Tails 🌀",    f"{tails}  ({100-pct_h:.1f}%)")
            st.metric("Expected P(H)", f"{p_heads:.2f}", delta=f"{pct_h/100 - p_heads:+.3f} vs true p")
        else:
            st.info("No flips yet.")

        if st.button("🗑️ Reset Session"):
            for k in ["flip_history", "last_flip"]:
                st.session_state.pop(k, None)
            st.rerun()

    # ── Donut chart ───────────────────────────────────────────────────────────
    history = st.session_state.get("flip_history", [])
    if history:
        st.markdown("---")
        col_donut, col_bar = st.columns(2)
        heads = sum(history); tails = len(history) - heads

        with col_donut:
            fig = go.Figure(go.Pie(
                labels=["Heads 👑", "Tails 🌀"],
                values=[heads, tails],
                hole=0.55,
                marker_colors=["#f4c430", "#555555"],
                textinfo="label+percent",
                textfont_size=14,
            ))
            fig.update_layout(title="Heads vs Tails", height=320, **DARK_LAYOUT,
                              margin=dict(l=10,r=10,t=50,b=10))
            st.plotly_chart(fig, use_container_width=True)

        with col_bar:
            # Last 100 flips bar
            last100 = history[-100:]
            fig2 = go.Figure(go.Bar(
                x=list(range(1, len(last100)+1)),
                y=last100,
                marker_color=["#f4c430" if f==1 else "#555" for f in last100],
                showlegend=False,
            ))
            fig2.update_layout(
                title=f"Last {len(last100)} Flips  (Gold=H, Grey=T)",
                xaxis_title="Flip #", yaxis=dict(tickvals=[0,1], ticktext=["T","H"]),
                height=320, **DARK_LAYOUT,
                margin=dict(l=40,r=10,t=50,b=40),
            )
            st.plotly_chart(fig2, use_container_width=True)
