"""
page_lln.py  —  Law of Large Numbers + Central Limit Theorem visualiser.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from src.utils import flip_coins, running_proportion, DARK_LAYOUT


def render():
    st.markdown("""
    <div class="hero">
        <h1>📈 Law of Large Numbers</h1>
        <p>Watch the proportion of Heads converge to the true probability as n grows.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    The **Law of Large Numbers** states that as the number of trials increases,
    the sample mean converges to the expected value (true probability).
    The **Central Limit Theorem** tells us the *distribution* of sample means
    becomes Normal regardless of the underlying distribution.
    """)

    col_ctrl, _ = st.columns([1, 2])
    with col_ctrl:
        n_flips   = st.slider("Number of flips", 10, 100_000, 1_000)
        n_series  = st.slider("Number of series (paths)", 1, 10, 3)
        p_heads   = st.slider("True P(Heads)", 0.1, 0.9, 0.5, 0.01)
        run_btn   = st.button("▶️ Simulate", use_container_width=True, type="primary")

    if run_btn or "lln_data" in st.session_state:
        if run_btn:
            series = []
            for i in range(n_series):
                flips = flip_coins(n_flips, p_heads, seed=i)
                series.append(running_proportion(flips))
            st.session_state["lln_data"] = (series, n_flips, p_heads)

        series, nf, ph = st.session_state["lln_data"]
        x = np.arange(1, nf + 1)

        # ── Convergence chart ─────────────────────────────────────────────────
        palette = ["#f4c430","#e67e22","#e74c3c","#9b59b6","#3498db",
                   "#1abc9c","#2ecc71","#f39c12","#e91e63","#00bcd4"]
        fig = go.Figure()
        for i, s in enumerate(series):
            fig.add_trace(go.Scatter(
                x=x, y=s, mode="lines", name=f"Series {i+1}",
                line=dict(color=palette[i % len(palette)], width=1.5),
                opacity=0.85,
            ))
        fig.add_hline(y=ph, line_dash="dash", line_color="#ffffff",
                      annotation_text=f"True p = {ph}", annotation_position="right")
        fig.add_hline(y=ph+0.05, line_dash="dot", line_color="#ff6b6b", opacity=0.4)
        fig.add_hline(y=ph-0.05, line_dash="dot", line_color="#ff6b6b", opacity=0.4)
        fig.update_xaxes(type="log", title_text="Number of Flips (log scale)")
        fig.update_yaxes(title_text="Proportion of Heads", range=[0, 1])
        fig.update_layout(
            title="Convergence of P(Heads) — Law of Large Numbers",
            legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center"),
            height=420, **DARK_LAYOUT,
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Red dotted lines = ±5% band. Log x-axis shows how quickly convergence happens.")

        # ── CLT: distribution of sample means ────────────────────────────────
        st.subheader("🔔 Central Limit Theorem")
        st.markdown("Distribution of average Heads proportion across **1,000 independent experiments**.")

        sample_means = [
            np.mean(flip_coins(200, ph, seed=i+1000))
            for i in range(1000)
        ]
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(
            x=sample_means, nbinsx=40,
            marker_color="#f4c430", opacity=0.75, name="Sample means",
        ))
        # Overlay normal curve
        mu, sigma = np.mean(sample_means), np.std(sample_means)
        xs = np.linspace(mu - 4*sigma, mu + 4*sigma, 200)
        from scipy.stats import norm
        ys = norm.pdf(xs, mu, sigma) * 1000 * (max(sample_means)-min(sample_means)) / 40
        fig2.add_trace(go.Scatter(x=xs, y=ys, mode="lines",
                                  line=dict(color="#e74c3c", width=2.5),
                                  name="Normal fit"))
        fig2.add_vline(x=ph, line_dash="dash", line_color="#fff",
                       annotation_text=f"True p={ph}")
        fig2.update_layout(
            title="CLT: Distribution of Mean(Heads) over 1,000 experiments (n=200 each)",
            xaxis_title="Sample Mean", yaxis_title="Count",
            height=360, **DARK_LAYOUT,
            legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center"),
        )
        st.plotly_chart(fig2, use_container_width=True)
        st.metric("Estimated Mean", f"{mu:.4f}", delta=f"{mu - ph:+.4f} vs true p")
        st.metric("Std Dev of Means", f"{sigma:.4f}",
                  delta=f"Theory: {np.sqrt(ph*(1-ph)/200):.4f}")
