import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from scipy import stats

# =====================================================
# ZIPTTO NIGHT OWL — PUBLIC DEMO DASHBOARD
# All figures below are synthetic and illustrative.
# No competition dataset or customer-level records are used.
# =====================================================

st.set_page_config(
    page_title="Zippto Night Owl | Demo",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- DESIGN --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp { background: #0B1120; color: #E5E7EB; }
[data-testid="stSidebar"] { background: #111B2E; border-right: 1px solid #25334A; }
[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
.main .block-container { padding: 2rem 3rem; max-width: 1500px; }
h1, h2, h3 { color: #F8FAFC !important; }
[data-testid="stMetric"] {
    background: #151F32; border: 1px solid #263750;
    border-radius: 14px; padding: 18px;
}
[data-testid="stMetricLabel"] { color: #94A3B8 !important; }
[data-testid="stMetricValue"] { color: #F8FAFC !important; font-weight: 800; }
.stPlotlyChart { background: #111B2E; border: 1px solid #263750; border-radius: 14px; padding: 8px; }
.demo-banner {
    background: #3B2F16; border: 1px solid #8A6D2F; color: #FDE68A;
    padding: 12px 16px; border-radius: 10px; margin: 10px 0 22px 0;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

# -------------------- SYNTHETIC DATA --------------------
@st.cache_data
def make_demo_data():
    rng = np.random.default_rng(20261226)

    overview = pd.DataFrame([{
        "total_orders": 125400,
        "customers": 18400,
        "total_gmv": 62500000.00,
        "net_gmv": 60350000.00,
        "aov": 498.40,
        "night_orders": 12500,
        "day_orders": 112900,
    }])

    day_night = pd.DataFrame([
        {"period": "Day", "orders": 112900, "aov": 512.80, "avg_delivery_fee": 14.20, "avg_delivery_time": 8.90},
        {"period": "Night", "orders": 12500, "aov": 421.60, "avg_delivery_fee": 10.80, "avg_delivery_time": 11.70},
    ])

    n = 1200
    groups = np.array(["control"] * (n // 2) + ["free_delivery"] * (n // 2))
    rng.shuffle(groups)
    previous_orders = rng.poisson(3.4, n)
    order_lift = np.where(groups == "free_delivery", 0.14, 0.0)
    experiment_orders = rng.poisson(3.4 + order_lift, n)
    previous_gmv = np.maximum(0, rng.normal(1960, 900, n))
    gmv_lift = np.where(groups == "free_delivery", 83, 0)
    experiment_gmv = np.maximum(0, rng.normal(1960 + gmv_lift, 950, n))

    experiment = pd.DataFrame({
        "customer_id": [f"DEMO-{i:05d}" for i in range(n)],
        "experiment_group": groups,
        "previous_orders": previous_orders,
        "experiment_orders": experiment_orders,
        "previous_net_gmv": previous_gmv,
        "experiment_net_gmv": experiment_gmv,
    })

    # Synthetic contribution values illustrate the trade-off:
    # free delivery increases activity but reduces contribution/customer.
    contribution_values = np.where(
        groups == "control",
        rng.normal(316, 95, n),
        rng.normal(302, 95, n),
    )
    contribution = pd.DataFrame({
        "customer_id": experiment["customer_id"],
        "experiment_group": groups,
        "contribution": contribution_values,
    })

    return overview, day_night, experiment, contribution


overview, day_night, experiment, contribution = make_demo_data()
overview = overview.iloc[0]

experiment["order_change"] = experiment["experiment_orders"] - experiment["previous_orders"]
experiment["gmv_change"] = experiment["experiment_net_gmv"] - experiment["previous_net_gmv"]


def welch_test(data, metric):
    control = data.loc[data.experiment_group == "control", metric]
    treatment = data.loc[data.experiment_group == "free_delivery", metric]
    result = stats.ttest_ind(treatment, control, equal_var=False)
    return treatment.mean() - control.mean(), result.pvalue


order_difference, order_p = welch_test(experiment, "order_change")
gmv_difference, gmv_p = welch_test(experiment, "gmv_change")
contribution_difference, contribution_p = welch_test(contribution, "contribution")

contribution_summary = (
    contribution.groupby("experiment_group")
    .agg(mean=("contribution", "mean"), total=("contribution", "sum"), customers=("customer_id", "count"))
    .reset_index()
)


def style_chart(fig, height=370):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111B2E",
        plot_bgcolor="#111B2E",
        font=dict(family="Inter", color="#DCE6F2"),
        title_font=dict(size=17, color="#F8FAFC"),
        height=height,
        margin=dict(l=25, r=25, t=65, b=35),
        legend_title_text="",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#263750")
    return fig


def section_header(title, subtitle):
    st.markdown(f"## {title}")
    st.caption(subtitle)


# -------------------- SIDEBAR / HEADER --------------------
st.sidebar.markdown("""
<div style="padding:15px 5px 25px;">
  <div style="font-size:30px;">🌙 <b>ZIPTTO</b></div>
  <div style="color:#38BDF8;letter-spacing:2px;font-size:12px;">ANALYTICS PRO</div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "WORKSPACE",
    ["Executive Overview", "Day vs Night", "Experiment Analysis", "Contribution Analysis"],
)
st.sidebar.markdown("---")
st.sidebar.caption("PUBLIC DEMONSTRATION")
st.sidebar.caption("Python • SQL • DuckDB • Streamlit")

st.markdown("""
<div style="margin-bottom:18px;">
  <p style="color:#38BDF8;letter-spacing:2px;font-size:11px;">BUSINESS INTELLIGENCE</p>
  <h1 style="margin:0;">Zippto Night Owl</h1>
  <p style="color:#94A3B8;">Experiment evaluation and business performance dashboard</p>
</div>
<div class="demo-banner">
  <b>DEMO MODE — SYNTHETIC DATA ONLY</b><br>
  This public dashboard uses illustrative sample data. It does not display the original
  competition dataset, actual customer records, or verified competition results.
</div>
""", unsafe_allow_html=True)

# -------------------- PAGE 1: EXECUTIVE OVERVIEW --------------------
if page == "Executive Overview":
    section_header("Executive Overview", "Illustrative business metrics for the public dashboard demonstration.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Delivered Orders", f"{int(overview.total_orders):,}")
    c2.metric("Night Orders", f"{int(overview.night_orders):,}", f"{overview.night_orders / overview.total_orders:.2%} of sample")
    c3.metric("Unique Customers", f"{int(overview.customers):,}")
    c4.metric("Average Order Value", f"₹{overview.aov:,.2f}")

    st.markdown("---")
    left, right = st.columns(2)
    with left:
        st.markdown("### Experiment activity")
        st.metric("Order Change / Customer", f"{order_difference:+.3f}")
        st.metric("Net GMV Change / Customer", f"₹{gmv_difference:+,.2f}")
    with right:
        st.markdown("### Contribution performance")
        control_value = contribution_summary.loc[contribution_summary.experiment_group == "control", "mean"].iloc[0]
        free_value = contribution_summary.loc[contribution_summary.experiment_group == "free_delivery", "mean"].iloc[0]
        st.metric("Control Contribution / Customer", f"₹{control_value:,.2f}")
        st.metric("Free Delivery Contribution / Customer", f"₹{free_value:,.2f}")

    st.markdown("---")
    st.markdown("### Illustrative strategic interpretation")
    if contribution_difference < 0:
        st.warning("In this synthetic example, Free Delivery increases measured activity but lowers contribution per customer. Treat this as a demonstration, not a real business finding.")
    else:
        st.info("In this synthetic example, Free Delivery shows higher contribution per customer. Treat this as a demonstration, not a real business finding.")

# -------------------- PAGE 2: DAY VS NIGHT --------------------
elif page == "Day vs Night":
    section_header("Day vs Night Performance", "Illustrative comparison of order volume, average order value and delivery operations.")
    fig = px.bar(day_night, x="period", y="orders", color="period", title="Delivered Order Volume", text_auto=",")
    st.plotly_chart(style_chart(fig), use_container_width=True)

    fig = px.bar(day_night, x="period", y="aov", color="period", title="Average Order Value (₹)", text_auto=".2f")
    st.plotly_chart(style_chart(fig), use_container_width=True)

    fig = px.bar(day_night, x="period", y="avg_delivery_time", color="period", title="Average Delivery Time (Minutes)", text_auto=".2f")
    st.plotly_chart(style_chart(fig), use_container_width=True)

    st.markdown("### Demo data table")
    display_df = day_night.rename(columns={
        "period": "Period", "orders": "Delivered Orders", "aov": "Average Order Value",
        "avg_delivery_fee": "Average Delivery Fee", "avg_delivery_time": "Average Delivery Time",
    })
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# -------------------- PAGE 3: EXPERIMENT ANALYSIS --------------------
elif page == "Experiment Analysis":
    section_header("Experiment Analysis", "Synthetic customer-level Control vs Free Delivery comparison.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Order Change / Customer", f"{order_difference:+.3f}")
    c2.metric("Net GMV Change / Customer", f"₹{gmv_difference:+,.2f}")
    c3.metric("Demo Customers", f"{len(experiment):,}")

    summary = (
        experiment.groupby("experiment_group")
        .agg(customers=("customer_id", "count"), avg_order_change=("order_change", "mean"), avg_gmv_change=("gmv_change", "mean"))
        .reset_index()
    )
    left, right = st.columns(2)
    with left:
        fig = px.bar(summary, x="experiment_group", y="avg_order_change", color="experiment_group", title="Order Change per Customer", text_auto=".3f")
        st.plotly_chart(style_chart(fig), use_container_width=True)
    with right:
        fig = px.bar(summary, x="experiment_group", y="avg_gmv_change", color="experiment_group", title="Net GMV Change per Customer (₹)", text_auto=".2f")
        st.plotly_chart(style_chart(fig), use_container_width=True)

    st.markdown("### Statistical demonstration")
    s1, s2 = st.columns(2)
    s1.metric("Order Change p-value", f"{order_p:.6f}")
    s2.metric("Net GMV Change p-value", f"{gmv_p:.6f}")
    st.caption("P-values are calculated from synthetic sample data and must not be interpreted as evidence about the competition experiment.")
    st.dataframe(summary, use_container_width=True, hide_index=True)

# -------------------- PAGE 4: CONTRIBUTION ANALYSIS --------------------
elif page == "Contribution Analysis":
    section_header("Contribution & Profitability", "Illustrative customer-level contribution comparison.")
    control_value = contribution_summary.loc[contribution_summary.experiment_group == "control", "mean"].iloc[0]
    free_value = contribution_summary.loc[contribution_summary.experiment_group == "free_delivery", "mean"].iloc[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Control / Customer", f"₹{control_value:,.2f}")
    c2.metric("Free Delivery / Customer", f"₹{free_value:,.2f}")
    c3.metric("Difference", f"₹{contribution_difference:,.2f}")

    fig = px.bar(contribution_summary, x="experiment_group", y="mean", color="experiment_group", title="Contribution per Demo Customer", text_auto=".2f")
    st.plotly_chart(style_chart(fig), use_container_width=True)

    st.markdown("### Statistical demonstration")
    st.metric("Contribution Difference p-value", f"{contribution_p:.6f}")
    st.caption("This statistical result is generated from synthetic data solely to demonstrate the dashboard's analytical workflow.")
    st.dataframe(contribution_summary, use_container_width=True, hide_index=True)
    st.warning("A real rollout decision requires validation against authorized, complete business data and verified cost assumptions.")

# -------------------- FOOTER --------------------
st.markdown("""
<br><hr>
<div style="text-align:center;color:#64748B;font-size:12px;padding:12px;">
  ZIPTTO NIGHT OWL ANALYTICS PRO
  <br>Public Demo • Synthetic Data • Experiment Evaluation
</div>
""", unsafe_allow_html=True)
