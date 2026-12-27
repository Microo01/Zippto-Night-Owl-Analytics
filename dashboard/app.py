import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Public dashboard uses precomputed aggregate results only.
# No DuckDB connection, customer IDs, order IDs, or raw records are loaded.

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0B1120; color: #E5E7EB; }
[data-testid="stSidebar"] { background: #111B2E; border-right: 1px solid #25334A; }
[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
.main .block-container { padding: 2rem 3rem; max-width: 1500px; }
h1, h2, h3 { color: #F8FAFC !important; }
[data-testid="stMetric"] { background: #151F32; border: 1px solid #263750; border-radius: 14px; padding: 18px; }
[data-testid="stMetricLabel"] { color: #94A3B8 !important; }
[data-testid="stMetricValue"] { color: #F8FAFC !important; font-weight: 800; }
.stPlotlyChart { background: #111B2E; border: 1px solid #263750; border-radius: 14px; padding: 8px; }
</style>
""", unsafe_allow_html=True)

# -------------------- Aggregate source figures --------------------
overview = {
    "total_orders": 316981,
    "customers": 40334,
    "total_gmv": 179631206.20,
    "net_gmv": 175923146.20,
    "aov": 566.69,
    "night_orders": 29343,
    "day_orders": 287638,
}

day_night = pd.DataFrame([
    {"Period": "Day", "Delivered Orders": 287638, "GMV": 165691051.94,
     "Net Revenue": 162301770.07, "Average Order Value": 576.04,
     "Average Delivery Time": 9.12},
    {"Period": "Night", "Delivered Orders": 29343, "GMV": 13940154.26,
     "Net Revenue": 13622075.32, "Average Order Value": 475.08,
     "Average Delivery Time": 12.51},
])

experiment = pd.DataFrame([
    {"Group": "Control", "Assigned Customers": 20902, "Customers with Delivered Orders": 18698,
     "Delivered Orders": 85101, "Avg Orders per Assigned Customer": 4.07,
     "GMV per Assigned Customer (₹)": 2272.46, "AOV (₹)": 558.15,
     "Repeat Customer Rate": 75.46, "On-time Delivery Rate": 68.86},
    {"Group": "Free Delivery", "Assigned Customers": 21098, "Customers with Delivered Orders": 18882,
     "Delivered Orders": 88625, "Avg Orders per Assigned Customer": 4.20,
     "GMV per Assigned Customer (₹)": 2346.43, "AOV (₹)": 558.59,
     "Repeat Customer Rate": 75.57, "On-time Delivery Rate": 68.94},
])

contribution = pd.DataFrame([
    {"Group": "Control", "Contribution (₹)": 6613680.58,
     "Contribution per Assigned Customer (₹)": 316.41,
     "Contribution per Order (₹)": 77.72, "Night Orders": 13589},
    {"Group": "Free Delivery", "Contribution (₹)": 6370907.93,
     "Contribution per Assigned Customer (₹)": 301.97,
     "Contribution per Order (₹)": 71.89, "Night Orders": 15754},
])

# Statistical tests on customer-level observations; only aggregate results shown.
stat_tests = pd.DataFrame([
    {"Metric": "Order change per customer", "Free Delivery − Control": 0.135755,
     "p-value": 4.408021e-06, "95% CI lower": 0.077807, "95% CI upper": 0.193703},
    {"Metric": "Net GMV change per customer (₹)", "Free Delivery − Control": 83.30496,
     "p-value": 2.169e-06, "95% CI lower": 48.84, "95% CI upper": 117.77},
    {"Metric": "Contribution per assigned customer (₹)", "Free Delivery − Control": -14.4464,
     "p-value": 3.8996e-06, "95% CI lower": -20.5788, "95% CI upper": -8.3139},
])

st.sidebar.markdown("""
<div style="padding:15px 5px 25px;">
  <div style="font-size:30px;">🌙 <b>ZIPTTO</b></div>
  <div style="color:#38BDF8;letter-spacing:2px;font-size:12px;">ANALYTICS PRO</div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio("WORKSPACE", [
    "Executive Overview", "Day vs Night", "Experiment Analysis", "Contribution Analysis"
])
st.sidebar.markdown("---")
st.sidebar.caption("NIGHT OWL EXPERIMENT")
st.sidebar.caption("Python • SQL • DuckDB • Streamlit")
st.sidebar.caption("Public view: aggregate results only")

st.markdown("""
<div style="margin-bottom:25px;">
  <p style="color:#38BDF8;letter-spacing:2px;font-size:11px;">BUSINESS INTELLIGENCE</p>
  <h1 style="margin:0;">Zippto Night Owl</h1>
  <p style="color:#94A3B8;">Experiment evaluation and business performance | 3 Aug – 22 Nov 2026 dataset</p>
</div>
""", unsafe_allow_html=True)

def chart_style(fig, height=370):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="#111B2E", plot_bgcolor="#111B2E",
        font=dict(family="Inter", color="#DCE6F2"), height=height,
        margin=dict(l=25, r=25, t=65, b=35), legend_title_text=""
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#263750")
    return fig

if page == "Executive Overview":
    st.header("Executive Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Delivered Orders", f'{overview["total_orders"]:,}')
    c2.metric("Night Orders", f'{overview["night_orders"]:,}', "9.26% of full dataset")
    c3.metric("Unique Customers", f'{overview["customers"]:,}')
    c4.metric("Average Order Value", "₹566.69")

    st.markdown("---")
    left, right = st.columns(2)
    left.metric("Additional Orders / Customer", "+0.1358", "Free Delivery vs Control")
    left.metric("Net GMV Change / Customer", "+₹83.30", "Free Delivery vs Control")
    right.metric("Control Contribution / Customer", "₹316.41")
    right.metric("Free Delivery Contribution / Customer", "₹301.97")
    st.markdown("### Strategic Interpretation")
    st.warning("Free Delivery increased delivered-order activity and net GMV per assigned customer, but reduced contribution per assigned customer by ₹14.45. Avoid an unconditional rollout; evaluate targeted eligibility and cost controls.")

elif page == "Day vs Night":
    st.header("Day vs Night Performance")
    st.caption("Full cleaned delivered-order dataset: 3 Aug – 22 Nov 2026. This is not limited to the experiment period.")
    left, right = st.columns(2)
    left.plotly_chart(chart_style(px.bar(day_night, x="Period", y="Delivered Orders",
                                         color="Period", title="Delivered Order Volume",
                                         text_auto=",")), use_container_width=True)
    right.plotly_chart(chart_style(px.bar(day_night, x="Period", y="Average Order Value",
                                          color="Period", title="Average Order Value (₹)",
                                          text_auto=".2f")), use_container_width=True)
    st.plotly_chart(chart_style(px.bar(day_night, x="Period", y="Average Delivery Time",
                                       color="Period", title="Average Delivery Time (Minutes)",
                                       text_auto=".2f")), use_container_width=True)
    st.dataframe(day_night, use_container_width=True, hide_index=True)

elif page == "Experiment Analysis":
    st.header("Experiment Analysis")
    st.caption("Experiment assignment began 28 Sep 2026. Figures below are aggregate group-level results.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Order Change / Customer", "+0.1358")
    c2.metric("Net GMV Change / Customer", "+₹83.30")
    c3.metric("Assigned Customers", "42,000")
    left, right = st.columns(2)
    left.plotly_chart(chart_style(px.bar(experiment, x="Group", y="Avg Orders per Assigned Customer",
                                         color="Group", title="Average Orders per Assigned Customer",
                                         text_auto=".2f")), use_container_width=True)
    right.plotly_chart(chart_style(px.bar(experiment, x="Group", y="GMV per Assigned Customer (₹)",
                                          color="Group", title="GMV per Assigned Customer (₹)",
                                          text_auto=".2f")), use_container_width=True)
    st.subheader("Group Summary")
    st.dataframe(experiment, use_container_width=True, hide_index=True)
    st.subheader("Statistical Evidence")
    st.dataframe(stat_tests.iloc[:2], use_container_width=True, hide_index=True)
    st.caption("Welch two-sample tests were performed on customer-level observations. Only aggregate test outputs are displayed here.")

elif page == "Contribution Analysis":
    st.header("Contribution & Profitability")
    c1, c2, c3 = st.columns(3)
    c1.metric("Control / Customer", "₹316.41")
    c2.metric("Free Delivery / Customer", "₹301.97")
    c3.metric("Difference", "−₹14.45", "Free Delivery vs Control")
    fig = px.bar(contribution, x="Group", y="Contribution per Assigned Customer (₹)",
                 color="Group", title="Contribution per Assigned Customer", text_auto=".2f")
    st.plotly_chart(chart_style(fig), use_container_width=True)
    st.dataframe(contribution, use_container_width=True, hide_index=True)
    st.subheader("Statistical Evidence")
    st.dataframe(stat_tests.iloc[[2]], use_container_width=True, hide_index=True)
    st.warning("The contribution difference is statistically significant and negative. Evaluate targeted Free Delivery rather than an unconditional rollout.")
    st.caption("Contribution model uses the stated 22% goods margin, ₹7 packaging cost, hourly rider costs and allocated night store cost assumptions.")

st.markdown("""
<br><hr>
<div style="text-align:center;color:#64748B;font-size:12px;padding:12px;">
ZIPTTO NIGHT OWL ANALYTICS PRO<br>
Public dashboard • Aggregate business findings • No customer-level records
</div>
""", unsafe_allow_html=True)
