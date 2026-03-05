"""
page_bayesian.py  —  Bayesian belief updater: estimate coin fairness from flips.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from scipy.stats import beta as beta_dist
from src.utils import flip_coins, DARK_LAYOUT


def render():
    st.markdown("""
    <div class="hero">
        <h1>🧠 Bayesian Coin Fairness Updater</h1>
        <p>Start with a belief about the coin. Update it with evidence.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    **Bayesian inference** lets us update our beliefs as new data arrives.
    For a coin, we use a **Beta distribution** as our prior — it's
    conjugate to the Binomial, meaning the posterior is also Beta.

    > **Posterior = Beta(α + Heads, β + Tails)**
    """)
    st.latex(r"P(p \mid data) \propto p^{\alpha + H - 1}(1-p)^{\beta + T - 1}")

    col_ctrl, col_viz = st.columns([1, 1.4], gap="large")

    with col_ctrl:
        st.subheader("🎚️ Prior Belief (Beta distribution)")
        alpha_prior = st.slider("α (prior Heads strength)", 0.5, 20.0, 1.0, 0.5,
                                help="α=1, β=1 = uniform/uninformed prior")
        beta_prior  = st.slider("β (prior Tails strength)", 0.5, 20.0, 1.0, 0.5)
        true_p      = st.slider("True coin P(Heads) [hidden]", 0.1, 0.9, 0.5, 0.01)

        st.markdown("---")
        st.subheader("🔬 Observe Evidence")
        n_obs  = st.slider("Flip n coins to observe", 1, 500, 50)
        obs_btn = st.button("👁️ Observe Flips", use_container_width=True, type="primary")
        reset_btn = st.button("🔄 Reset Beliefs", use_container_width=True)

        if reset_btn:
            st.session_state.pop("bayes_heads", None)
            st.session_state.pop("bayes_tails", None)

        if obs_btn:
            flips = flip_coins(n_obs, true_p)
            h = int(np.sum(flips)); t = n_obs - h
            st.session_state["bayes_heads"] = st.session_state.get("bayes_heads", 0) + h
            st.session_state["bayes_tails"] = st.session_state.get("bayes_tails", 0) + t

        obs_h = st.session_state.get("bayes_heads", 0)
        obs_t = st.session_state.get("bayes_tails", 0)
        st.metric("Observed Heads", obs_h)
        st.metric("Observed Tails", obs_t)

        alpha_post = alpha_prior + obs_h
        beta_post  = beta_prior  + obs_t
        post_mean  = alpha_post / (alpha_post + beta_post)
        st.metric("Posterior Mean P(Heads)", f"{post_mean:.4f}",
                  delta=f"{post_mean - true_p:+.4f} vs true {true_p}")

    with col_viz:
        p_range = np.linspace(0.001, 0.999, 400)
        prior_pdf = beta_dist.pdf(p_range, alpha_prior, beta_prior)
        post_pdf  = beta_dist.pdf(p_range, alpha_post,  beta_post)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=p_range, y=prior_pdf, mode="lines",
                                 name="Prior", line=dict(color="#555", width=2, dash="dash")))
        fig.add_trace(go.Scatter(x=p_range, y=post_pdf, mode="lines",
                                 name="Posterior", line=dict(color="#f4c430", width=3),
                                 fill="tozeroy", fillcolor="rgba(244,196,48,0.15)"))
        fig.add_vline(x=true_p, line_dash="dot", line_color="#e74c3c",
                      annotation_text=f"True p={true_p}")
        fig.add_vline(x=post_mean, line_dash="dash", line_color="#2ecc71",
                      annotation_text=f"Posterior mean={post_mean:.3f}",
                      annotation_position="top left")
        fig.update_layout(
            title="Prior → Posterior Belief Update",
            xaxis_title="Coin Bias p (P of Heads)",
            yaxis_title="Probability Density",
            legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center"),
            height=400, **DARK_LAYOUT,
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Gold curve = posterior (belief after evidence). Grey dashed = prior (before evidence). "
                   "Red = true hidden bias. Watch the posterior sharpen around the truth as n grows!")

        # 95% credible interval
        lo = beta_dist.ppf(0.025, alpha_post, beta_post)
        hi = beta_dist.ppf(0.975, alpha_post, beta_post)
        st.info(f"**95% Credible Interval:** [{lo:.3f}, {hi:.3f}]  "
                f"— We believe the true p lies in this range with 95% probability.")
