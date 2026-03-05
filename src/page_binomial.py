"""
page_binomial.py  —  Binomial distribution explorer with live probability calc.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from scipy.stats import binom
from src.utils import DARK_LAYOUT


def render():
    st.markdown("""
    <div class="hero">
        <h1>🔔 Binomial Distribution</h1>
        <p>Calculate exact probabilities for any number of Heads in n flips.</p>
    </div>
    """, unsafe_allow_html=True)

    st.latex(r"P(X = k) = inom{n}{k} p^k (1-p)^{n-k}")

    col_ctrl, col_viz = st.columns([1, 1.5], gap="large")

    with col_ctrl:
        st.subheader("🎚️ Parameters")
        n = st.slider("n — number of flips", 1, 200, 20)
        p = st.slider("p — P(Heads)", 0.01, 0.99, 0.50, 0.01)
        k_target = st.slider("k — Heads you want to highlight", 0, n, n // 2)

        st.markdown("---")
        st.subheader("📐 Probability Query")
        query_type = st.selectbox("Calculate P(X ...)", ["= k exactly", "≤ k (CDF)", "≥ k", "> k", "< k"])

        # Compute answer
        if query_type == "= k exactly":
            prob = binom.pmf(k_target, n, p)
            label = f"P(X = {k_target})"
        elif query_type == "≤ k (CDF)":
            prob = binom.cdf(k_target, n, p)
            label = f"P(X ≤ {k_target})"
        elif query_type == "≥ k":
            prob = 1 - binom.cdf(k_target - 1, n, p)
            label = f"P(X ≥ {k_target})"
        elif query_type == "> k":
            prob = 1 - binom.cdf(k_target, n, p)
            label = f"P(X > {k_target})"
        else:
            prob = binom.cdf(k_target - 1, n, p)
            label = f"P(X < {k_target})"

        st.metric(label, f"{prob:.6f}", delta=f"{prob*100:.2f}%")

        # Summary stats
        st.markdown("---")
        st.subheader("📊 Distribution Stats")
        mu    = n * p
        sigma = np.sqrt(n * p * (1 - p))
        st.metric("Mean (μ = np)",          f"{mu:.2f}")
        st.metric("Std Dev (σ)",            f"{sigma:.3f}")
        st.metric("Variance (σ²)",          f"{n*p*(1-p):.3f}")
        st.metric("95% interval",           f"[{max(0, mu-2*sigma):.1f}, {min(n, mu+2*sigma):.1f}]")

    with col_viz:
        st.subheader("📊 PMF — Probability Mass Function")
        k_all  = np.arange(0, n + 1)
        pmf    = binom.pmf(k_all, n, p)

        # Highlight based on query
        if query_type == "= k exactly":
            highlight = k_all == k_target
        elif query_type == "≤ k (CDF)":
            highlight = k_all <= k_target
        elif query_type == "≥ k":
            highlight = k_all >= k_target
        elif query_type == "> k":
            highlight = k_all > k_target
        else:
            highlight = k_all < k_target

        colors = ["#f4c430" if h else "#3d3200" for h in highlight]

        fig = go.Figure(go.Bar(x=k_all, y=pmf, marker_color=colors,
                               text=[f"{v:.3f}" if v > 0.01 else "" for v in pmf],
                               textposition="outside"))
        fig.add_vline(x=mu, line_dash="dash", line_color="#e74c3c",
                      annotation_text=f"μ={mu:.1f}")
        fig.update_layout(
            title=f"Binomial PMF  n={n}  p={p}",
            xaxis_title="k (Heads)", yaxis_title="P(X = k)",
            height=350, **DARK_LAYOUT,
            margin=dict(l=20,r=20,t=50,b=40),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Gold bars = highlighted region for **{label}** = {prob:.4f}")

        # CDF
        st.subheader("📈 CDF — Cumulative Distribution Function")
        cdf = binom.cdf(k_all, n, p)
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=k_all, y=cdf, mode="lines+markers",
                                  line=dict(color="#f4c430", width=2.5),
                                  marker=dict(size=6)))
        fig2.add_hline(y=0.5, line_dash="dot", line_color="#aaa",
                       annotation_text="50th pct")
        fig2.update_layout(
            title="Cumulative Distribution Function",
            xaxis_title="k", yaxis_title="P(X ≤ k)",
            height=280, **DARK_LAYOUT,
        )
        st.plotly_chart(fig2, use_container_width=True)
