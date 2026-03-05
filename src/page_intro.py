"""
page_intro.py  —  Conceptual overview of probability through coin tossing.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from src.utils import DARK_LAYOUT


def render():
    st.markdown("""
    <div class="hero">
        <h1>🪙 Coin Toss & Probability Explorer</h1>
        <p>From a single flip to the Central Limit Theorem — learn probability by doing.</p>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.subheader("📖 Why a Coin Toss?")
        st.markdown("""
The humble coin toss is the **foundation of probability theory**.
Every concept — from basic chance to Bayesian inference — can be
demonstrated with heads and tails.

| Concept | What it shows |
|---------|--------------|
| **Sample Space** | {Heads, Tails} — all possible outcomes |
| **Probability** | P(H) = 0.5 for a fair coin |
| **Law of Large Numbers** | Proportion → true p as n → ∞ |
| **Central Limit Theorem** | Sum of flips becomes Normal |
| **Binomial Distribution** | Exact probability of k Heads in n flips |
| **Bayesian Inference** | Update belief about fairness with evidence |
| **Gambler's Fallacy** | Past flips don't influence future flips |
        """)

        st.info("💡 **Key insight:** Each flip is **independent** — the coin has "
                "no memory. After 10 Heads in a row, P(Heads) is still 0.5.")

        st.subheader("🔢 The Core Formula")
        st.latex(r"P(X = k) = inom{n}{k} p^k (1-p)^{n-k}")
        st.markdown("""
Where:
- **n** = total flips
- **k** = desired number of Heads
- **p** = probability of Heads per flip
- **P(X=k)** = exact probability of getting exactly k Heads
        """)

    with col_right:
        st.subheader("🎲 Probability at a Glance")
        _intro_chart()

        st.subheader("🌍 Real-World Applications")
        apps = {
            "💹 Finance":        "Option pricing uses binomial trees — same math as coin flips.",
            "🧬 Genetics":       "Mendel's laws: allele inheritance follows binomial probability.",
            "🗳️ Polling":        "Margin of error = uncertainty around a proportion estimate.",
            "🤖 Machine Learning": "Bernoulli trials underlie logistic regression & naive Bayes.",
            "🎰 Gambling":       "Understanding streaks exposes the Gambler's Fallacy.",
            "🏥 Clinical Trials": "Treatment success/failure modelled as Bernoulli outcomes.",
        }
        for title, desc in apps.items():
            with st.expander(title):
                st.write(desc)


def _intro_chart():
    """Bar chart: probability of k Heads in 10 flips."""
    from scipy.stats import binom
    n, p = 10, 0.5
    k = np.arange(0, n + 1)
    probs = binom.pmf(k, n, p)

    fig = go.Figure(go.Bar(
        x=k, y=probs,
        marker_color=["#f4c430" if ki == 5 else "#6b5000" for ki in k],
        text=[f"{pr:.3f}" for pr in probs],
        textposition="outside",
    ))
    fig.update_layout(
        title="P(k Heads) in 10 Fair Flips",
        xaxis_title="k (Heads)", yaxis_title="Probability",
        height=340, **DARK_LAYOUT,
        margin=dict(l=20, r=20, t=50, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Gold bar = most likely outcome (5 Heads). Symmetric around n/2 for fair coin.")
