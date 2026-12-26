
import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px
from pathlib import Path
from scipy import stats

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Zippto Analytics Pro",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data" / "processed" / "zippto.duckdb"
)

# =====================================================
# 2. DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: #0B1120;
    color: #E5E7EB;
}
[data-testid="stSidebar"] {
    background: #111B2E;
    border-right: 1px solid #25334A;
}
[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}
.main .block-container {
    padding: 2rem 3rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #F8FAFC !important;
}
[data-testid="stMetric"] {
    background: #151F32;
    border: 1px solid #263750;
    border-radius: 14px;
    padding: 18px;
}
[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
}
[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
    font-weight: 800;
}
.stPlotlyChart {
    background: #111B2E;
    border: 1px solid #263750;
    border-radius: 14px;
    padding: 8px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOAD DATABASE
# =====================================================

@st.cache_data(ttl=60)
def load_data():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    db = duckdb.connect(
        str(DB_PATH),
        read_only=True
    )

    try:

        # EXECUTIVE OVERVIEW
        overview = db.execute("""
            SELECT
                COUNT(*) AS total_orders,
                COUNT(DISTINCT customer_id) AS customers,
                SUM(gmv) AS total_gmv,
                SUM(gmv - discount) AS net_gmv,
                AVG(gmv) AS aov,
                COUNT(*) FILTER (
                    WHERE is_night
                ) AS night_orders,
                COUNT(*) FILTER (
                    WHERE NOT is_night
                ) AS day_orders
            FROM clean_orders
        """).df()

        # DAY VS NIGHT
        day_night = db.execute("""
            SELECT
                CASE
                    WHEN is_night THEN 'Night'
                    ELSE 'Day'
                END AS period,

                COUNT(*) AS orders,
                AVG(gmv) AS aov,
                AVG(delivery_fee) AS avg_delivery_fee,
                AVG(delivered_minutes) AS avg_delivery_time

            FROM clean_orders
            GROUP BY period
            ORDER BY period
        """).df()

        # CUSTOMER-LEVEL EXPERIMENT
        experiment = db.execute("""
            SELECT
                a.customer_id,
                a.experiment_group,

                COUNT(o.order_id) FILTER (
                    WHERE o.order_date < a.assigned_at
                ) AS previous_orders,

                COUNT(o.order_id) FILTER (
                    WHERE o.order_date >= a.assigned_at
                ) AS experiment_orders,

                COALESCE(
                    SUM(o.gmv - o.discount) FILTER (
                        WHERE o.order_date < a.assigned_at
                    ), 0
                ) AS previous_net_gmv,

                COALESCE(
                    SUM(o.gmv - o.discount) FILTER (
                        WHERE o.order_date >= a.assigned_at
                    ), 0
                ) AS experiment_net_gmv

            FROM experiment_assignment a

            LEFT JOIN clean_orders o
                ON a.customer_id = o.customer_id

            GROUP BY
                a.customer_id,
                a.experiment_group,
                a.assigned_at
        """).df()

        # EXACT CUSTOMER-LEVEL CONTRIBUTION
        contribution = db.execute("""
            WITH order_contribution AS (

                SELECT
                    o.order_id,
                    o.customer_id,
                    a.experiment_group,
                    o.store_id,
                    o.order_date,

                    0.22 * (
                        o.gmv
                        - o.discount
                        + COALESCE(o.refund_gmv, 0)
                    ) AS goods_margin,

                    o.delivery_fee AS delivery_revenue,
                    7.0 AS packaging_cost,
                    r.rider_cost_per_order AS rider_cost,

                    CASE
                        WHEN o.is_night AND s.night_enabled
                        THEN 1
                        ELSE 0
                    END AS night_enabled_order

                FROM clean_orders o

                JOIN experiment_assignment a
                    ON o.customer_id = a.customer_id
                    AND o.order_date >= a.assigned_at

                LEFT JOIN cost_rider_by_hour r
                    ON o.order_hour = r.hour

                LEFT JOIN stores s
                    ON o.store_id = s.store_id
            ),

            store_night_totals AS (

                SELECT
                    store_id,
                    order_date,
                    COUNT(*) AS total_orders

                FROM order_contribution

                WHERE night_enabled_order = 1

                GROUP BY
                    store_id,
                    order_date
            ),

            order_level AS (

                SELECT
                    o.customer_id,
                    o.experiment_group,

                    o.goods_margin
                    + o.delivery_revenue
                    - o.packaging_cost
                    - o.rider_cost

                    - CASE
                        WHEN o.night_enabled_order = 1
                        THEN 2300.0 / t.total_orders
                        ELSE 0
                    END AS contribution

                FROM order_contribution o

                LEFT JOIN store_night_totals t
                    ON o.store_id = t.store_id
                    AND o.order_date = t.order_date
            ),

            customer_level AS (

                SELECT
                    customer_id,
                    experiment_group,
                    SUM(contribution) AS contribution

                FROM order_level

                GROUP BY
                    customer_id,
                    experiment_group
            )

            SELECT
                a.customer_id,
                a.experiment_group,

                COALESCE(
                    c.contribution, 0
                ) AS contribution

            FROM experiment_assignment a

            LEFT JOIN customer_level c
                ON a.customer_id = c.customer_id
                AND a.experiment_group = c.experiment_group
        """).df()

        return (
            overview,
            day_night,
            experiment,
            contribution
        )

    finally:
        db.close()


try:
    (
        overview,
        day_night,
        experiment,
        contribution
    ) = load_data()

except Exception as e:
    st.error(f"Database loading error: {e}")
    st.stop()


# =====================================================
# 4. CALCULATIONS
# =====================================================

overview = overview.iloc[0]

experiment["order_change"] = (
    experiment["experiment_orders"]
    - experiment["previous_orders"]
)

experiment["gmv_change"] = (
    experiment["experiment_net_gmv"]
    - experiment["previous_net_gmv"]
)


def group_mean(data, metric, group):

    return data.loc[
        data["experiment_group"] == group,
        metric
    ].mean()


def welch_test(data, metric):

    control = data.loc[
        data.experiment_group == "control",
        metric
    ]

    treatment = data.loc[
        data.experiment_group == "free_delivery",
        metric
    ]

    result = stats.ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    return (
        treatment.mean() - control.mean(),
        result.pvalue
    )


order_difference, order_p = welch_test(
    experiment, "order_change"
)

gmv_difference, gmv_p = welch_test(
    experiment, "gmv_change"
)

contribution_difference, contribution_p = welch_test(
    contribution, "contribution"
)


contribution_summary = (
    contribution.groupby("experiment_group")
    .agg(
        mean=("contribution", "mean"),
        total=("contribution", "sum"),
        customers=("customer_id", "count")
    )
    .reset_index()
)


# =====================================================
# 5. CHART DESIGN
# =====================================================

def style_chart(fig, height=370):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111B2E",
        plot_bgcolor="#111B2E",
        font=dict(
            family="Inter",
            color="#DCE6F2"
        ),
        title_font=dict(
            size=17,
            color="#F8FAFC"
        ),
        height=height,
        margin=dict(
            l=25,
            r=25,
            t=65,
            b=35
        ),
        legend_title_text=""
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#263750")

    return fig


def section_header(title, subtitle):

    st.markdown(f"## {title}")
    st.caption(subtitle)


# =====================================================
# 6. SIDEBAR
# =====================================================

st.sidebar.markdown("""
<div style="padding:15px 5px 25px;">
    <div style="font-size:30px;">🌙 <b>ZIPTTO</b></div>
    <div style="color:#38BDF8;letter-spacing:2px;font-size:12px;">
        ANALYTICS PRO
    </div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Overview",
        "Day vs Night",
        "Experiment Analysis",
        "Contribution Analysis"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("NIGHT OWL EXPERIMENT")
st.sidebar.caption("Python • SQL • DuckDB • Streamlit")

if st.sidebar.button("Refresh database data"):
    load_data.clear()
    st.rerun()


# =====================================================
# 7. MAIN HEADER
# =====================================================

st.markdown("""
<div style="margin-bottom:25px;">
    <p style="color:#38BDF8;letter-spacing:2px;font-size:11px;">
        BUSINESS INTELLIGENCE
    </p>
    <h1 style="margin:0;">Zippto Night Owl</h1>
    <p style="color:#94A3B8;">
        Live experiment evaluation and business performance
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 8. EXECUTIVE OVERVIEW
# =====================================================

if page == "Executive Overview":

    section_header(
        "Executive Overview",
        "Live metrics calculated from the project database."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Delivered Orders",
        f"{int(overview.total_orders):,}"
    )

    c2.metric(
        "Night Orders",
        f"{int(overview.night_orders):,}",
        f"{overview.night_orders / overview.total_orders:.2%} of total"
    )

    c3.metric(
        "Unique Customers",
        f"{int(overview.customers):,}"
    )

    c4.metric(
        "Average Order Value",
        f"₹{overview.aov:,.2f}"
    )

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.markdown("### 📈 Experiment Growth")

        st.metric(
            "Additional Orders / Customer",
            f"{order_difference:+.4f}"
        )

        st.metric(
            "Net GMV Change / Customer",
            f"₹{gmv_difference:+,.2f}"
        )

    with right:

        st.markdown("### 💰 Contribution Performance")

        control_value = group_mean(
            contribution,
            "contribution",
            "control"
        )

        free_value = group_mean(
            contribution,
            "contribution",
            "free_delivery"
        )

        st.metric(
            "Control Contribution / Customer",
            f"₹{control_value:,.2f}"
        )

        st.metric(
            "Free Delivery Contribution / Customer",
            f"₹{free_value:,.2f}"
        )

    st.markdown("---")

    st.markdown("### Strategic Interpretation")

    if contribution_difference < 0:

        st.warning(
            f"Free Delivery increases measured customer activity, "
            f"but contribution/customer is lower by "
            f"₹{abs(contribution_difference):,.2f}."
        )

    else:

        st.success(
            "Free Delivery currently shows higher contribution per customer."
        )


# =====================================================
# 9. DAY VS NIGHT
# =====================================================

elif page == "Day vs Night":

    section_header(
        "Day vs Night Performance",
        "Compare order volume, AOV and delivery operations."
    )

    # Chart 1: Order Volume
    fig = px.bar(
        day_night,
        x="period",
        y="orders",
        color="period",
        title="Delivered Order Volume",
        text_auto=","
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # Chart 2: Average Order Value
    fig = px.bar(
        day_night,
        x="period",
        y="aov",
        color="period",
        title="Average Order Value (₹)",
        text_auto=".2f"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # Chart 3: Average Delivery Time
    fig = px.bar(
        day_night,
        x="period",
        y="avg_delivery_time",
        color="period",
        title="Average Delivery Time (Minutes)",
        text_auto=".2f"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # Detailed Data Table
    st.markdown("### Day vs Night Data")

    display_df = day_night.rename(columns={
        "period": "Period",
        "orders": "Delivered Orders",
        "aov": "Average Order Value",
        "avg_delivery_fee": "Average Delivery Fee",
        "avg_delivery_time": "Average Delivery Time"
    })

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 10. EXPERIMENT ANALYSIS
# =====================================================

elif page == "Experiment Analysis":

    section_header(
        "Experiment Analysis",
        "Customer-level comparison of Control and Free Delivery."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Order Change / Customer",
        f"{order_difference:+.4f}"
    )

    c2.metric(
        "Net GMV Change / Customer",
        f"₹{gmv_difference:+,.2f}"
    )

    c3.metric(
        "Assigned Customers",
        f"{len(experiment):,}"
    )

    summary = (
        experiment.groupby("experiment_group")
        .agg(
            customers=("customer_id", "count"),
            avg_order_change=("order_change", "mean"),
            avg_gmv_change=("gmv_change", "mean")
        )
        .reset_index()
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            summary,
            x="experiment_group",
            y="avg_order_change",
            color="experiment_group",
            title="Order Change per Customer",
            text_auto=".4f"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            summary,
            x="experiment_group",
            y="avg_gmv_change",
            color="experiment_group",
            title="Net GMV Change per Customer (₹)",
            text_auto=".2f"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.markdown("### Statistical Evidence")

    s1, s2 = st.columns(2)

    s1.metric(
        "Order Change p-value",
        f"{order_p:.8f}"
    )

    s2.metric(
        "Net GMV Change p-value",
        f"{gmv_p:.8f}"
    )

    if order_p < 0.05 and gmv_p < 0.05:

        st.success(
            "Both customer-level differences are statistically "
            "significant at the 5% level."
        )

    else:

        st.info(
            "At least one difference is not statistically significant "
            "at the 5% level."
        )

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 11. CONTRIBUTION ANALYSIS
# =====================================================

elif page == "Contribution Analysis":

    section_header(
        "Contribution & Profitability",
        "Customer-level contribution with exact store-night cost allocation."
    )

    control_value = group_mean(
        contribution,
        "contribution",
        "control"
    )

    free_value = group_mean(
        contribution,
        "contribution",
        "free_delivery"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Control / Customer",
        f"₹{control_value:,.2f}"
    )

    c2.metric(
        "Free Delivery / Customer",
        f"₹{free_value:,.2f}"
    )

    c3.metric(
        "Difference",
        f"₹{contribution_difference:,.2f}"
    )

    fig = px.bar(
        contribution_summary,
        x="experiment_group",
        y="mean",
        color="experiment_group",
        title="Contribution per Assigned Customer",
        text_auto=".2f"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.markdown("### Statistical Evidence")

    st.metric(
        "Contribution Difference p-value",
        f"{contribution_p:.8f}"
    )

    if contribution_p < 0.05:

        st.success(
            "The contribution difference is statistically significant "
            "at the 5% level."
        )

    else:

        st.info(
            "The contribution difference is not statistically significant "
            "at the 5% level."
        )

    st.dataframe(
        contribution_summary,
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Evaluate targeted Free Delivery rather than an unconditional rollout."
    )


# =====================================================
# 12. FOOTER
# =====================================================

st.markdown("""
<br><hr>
<div style="text-align:center;color:#64748B;font-size:12px;padding:12px;">
    ZIPTTO NIGHT OWL ANALYTICS PRO
    <br>Live Business Intelligence • Experiment Evaluation • Profitability
</div>
""", unsafe_allow_html=True)
