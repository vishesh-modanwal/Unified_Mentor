import re
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Real Estate Buyer Intelligence",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
candidate_output_dirs = [
    BASE_DIR / "outputs",
    Path(__file__).resolve().parent / "outputs",
]
OUTPUT_DIR = next((path for path in candidate_output_dirs if path.exists()), candidate_output_dirs[0])


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    required_files = [
        "dashboard_data.csv",
        "cluster_profiles.csv",
        "cluster_distribution.csv",
        "purpose_profile.csv",
        "country_profile.csv",
        "region_profile.csv",
    ]

    missing_files = [
        file_name for file_name in required_files if not (OUTPUT_DIR / file_name).exists()
    ]

    if missing_files:
        st.error(
            "Missing output files in the project outputs folder: "
            + ", ".join(missing_files)
            + f". Checked: {OUTPUT_DIR}"
        )
        st.stop()

    dashboard_data = pd.read_csv(OUTPUT_DIR / "dashboard_data.csv")
    cluster_profiles = pd.read_csv(OUTPUT_DIR / "cluster_profiles.csv")
    cluster_distribution = pd.read_csv(OUTPUT_DIR / "cluster_distribution.csv")
    purpose_profile = pd.read_csv(OUTPUT_DIR / "purpose_profile.csv")
    country_profile = pd.read_csv(OUTPUT_DIR / "country_profile.csv")
    region_profile = pd.read_csv(OUTPUT_DIR / "region_profile.csv")

    return (
        dashboard_data,
        cluster_profiles,
        cluster_distribution,
        purpose_profile,
        country_profile,
        region_profile,
    )


(
    dashboard_data,
    cluster_profiles,
    cluster_distribution,
    purpose_profile,
    country_profile,
    region_profile,
) = load_data()


# ============================================================
# CLEAN DATA TYPES
# ============================================================

for frame_name in ["dashboard_data", "cluster_profiles", "cluster_distribution"]:
    frame = globals()[frame_name]
    if "cluster" in frame.columns:
        frame["cluster"] = pd.to_numeric(frame["cluster"], errors="coerce")
        frame = frame.dropna(subset=["cluster"]).copy()
        globals()[frame_name] = frame

# Rebind local variables after cleaning.
dashboard_data = globals()["dashboard_data"]
cluster_profiles = globals()["cluster_profiles"]
cluster_distribution = globals()["cluster_distribution"]


# ============================================================
# SEGMENT LABELS
# ============================================================

segment_labels = {
    0: "Lower-Value Property Profile",
    1: "Higher-Value Property Profile",
    2: "Multi-Property High-Accumulation Profile",
}

for frame in (
    dashboard_data,
    cluster_profiles,
    cluster_distribution,
    purpose_profile,
    country_profile,
    region_profile,
):
    if "cluster" in frame.columns and "segment_name" not in frame.columns:
        frame["segment_name"] = frame["cluster"].map(segment_labels)

if "cluster" in dashboard_data.columns:
    dashboard_data["segment_name"] = dashboard_data["cluster"].map(segment_labels)



# ============================================================
# ADVANCED UI / CSS
# ============================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 8% 8%, rgba(99,102,241,.18), transparent 28%),
        radial-gradient(circle at 92% 12%, rgba(14,165,233,.15), transparent 26%),
        radial-gradient(circle at 50% 95%, rgba(168,85,247,.12), transparent 30%),
        linear-gradient(135deg, #07111f 0%, #0b1220 50%, #101827 100%);
    color: #e5e7eb;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(8,15,28,.99), rgba(15,23,42,.98));
    border-right: 1px solid rgba(148,163,184,.14);
}
section[data-testid="stSidebar"] * { color: #e5e7eb !important; }

h1 {
    font-size: 2.65rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
    background: linear-gradient(90deg,#f8fafc,#93c5fd,#c4b5fd);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
h2, h3 { font-weight: 750 !important; }

.metric-card {
    background: linear-gradient(145deg,rgba(30,41,59,.84),rgba(15,23,42,.74));
    border: 1px solid rgba(148,163,184,.16);
    border-radius: 18px;
    padding: 20px 22px;
    min-height: 128px;
    box-shadow: 0 12px 35px rgba(0,0,0,.20), inset 0 1px 0 rgba(255,255,255,.04);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
}
.metric-card:hover {
    transform: translateY(-4px);
    border-color: rgba(129,140,248,.48);
    box-shadow: 0 18px 45px rgba(0,0,0,.30), 0 0 28px rgba(99,102,241,.10);
}
.metric-label {
    color:#94a3b8; font-size:.78rem; font-weight:650;
    text-transform:uppercase; letter-spacing:.08em;
}
.metric-value { color:#f8fafc; font-size:1.9rem; font-weight:800; margin-top:6px; }
.metric-sub { color:#64748b; font-size:.76rem; margin-top:5px; }

.hero {
    padding: 28px 32px; border-radius:24px; margin-bottom:20px;
    background:
        linear-gradient(120deg,rgba(30,41,59,.93),rgba(30,41,59,.55)),
        radial-gradient(circle at 80% 20%,rgba(59,130,246,.25),transparent 35%);
    border:1px solid rgba(148,163,184,.16);
    box-shadow:0 20px 55px rgba(0,0,0,.24);
}
.hero-kicker { color:#93c5fd; text-transform:uppercase; letter-spacing:.15em; font-size:.75rem; font-weight:750; }
.hero-title { color:#f8fafc; font-size:2.25rem; font-weight:850; margin:5px 0; }
.hero-text { color:#94a3b8; font-size:.98rem; max-width:900px; line-height:1.65; }

.section-card {
    padding:14px 18px; margin:22px 0 12px;
    border-left:4px solid #818cf8;
    background:rgba(30,41,59,.40);
    border-radius:0 14px 14px 0;
}
.section-card .title { color:#f8fafc; font-size:1.18rem; font-weight:750; }
.section-card .desc { color:#94a3b8; font-size:.82rem; margin-top:3px; }

.insight-box {
    background:linear-gradient(135deg,rgba(49,46,129,.28),rgba(15,23,42,.65));
    border:1px solid rgba(129,140,248,.20);
    border-radius:18px; padding:20px; line-height:1.8;
}
.pill {
    display:inline-block; padding:5px 11px; margin:3px 4px 3px 0;
    border-radius:999px; background:rgba(99,102,241,.14);
    border:1px solid rgba(129,140,248,.22);
    color:#c7d2fe; font-size:.76rem; font-weight:650;
}
hr { border-color:rgba(148,163,184,.12) !important; }
[data-testid="stDataFrame"] { border-radius:14px; overflow:hidden; border:1px solid rgba(148,163,184,.13); }
.stButton > button {
    border-radius:10px; border:1px solid rgba(129,140,248,.28);
    background:rgba(79,70,229,.16); color:#e0e7ff; font-weight:650;
}
.stButton > button:hover { border-color:rgba(129,140,248,.60); background:rgba(79,70,229,.28); }
div[data-baseweb="select"] > div {
    background:rgba(15,23,42,.75) !important;
    border-color:rgba(148,163,184,.18) !important;
    border-radius:10px !important;
}
button[data-baseweb="tab"] { font-weight:700; }
button[data-baseweb="tab"][aria-selected="true"] { color:#a5b4fc !important; }
.footer { text-align:center; color:#64748b; font-size:.78rem; padding:30px 0 5px; }
</style>
""", unsafe_allow_html=True)


def money(value):
    return f"${value:,.0f}"


def section_header(title, description):
    st.markdown(
        f"""
        <div class="section-card">
            <div class="title">{title}</div>
            <div class="desc">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label, value, sub=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_fig(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,.28)",
        font=dict(color="#cbd5e1"),
        title_font=dict(color="#f8fafc", size=16),
        legend=dict(
            bgcolor="rgba(15,23,42,.55)",
            bordercolor="rgba(148,163,184,.12)",
            borderwidth=1,
        ),
        margin=dict(l=20, r=20, t=60, b=35),
        hoverlabel=dict(bgcolor="#0f172a", bordercolor="#475569", font_size=13),
        xaxis=dict(gridcolor="rgba(148,163,184,.08)", zerolinecolor="rgba(148,163,184,.10)"),
        yaxis=dict(gridcolor="rgba(148,163,184,.08)", zerolinecolor="rgba(148,163,184,.10)"),
    )
    return fig


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Machine Learning â€¢ Real Estate Analytics</div>
        <div class="hero-title"> Real Estate Buyer Intelligence</div>
        <div class="hero-text">
            Explore buyer behavior, property-value patterns, geographic distribution,
            and machine-learning-based customer segments through an interactive
            intelligence dashboard.
        </div>
        <div style="margin-top:14px;">
            <span class="pill">K-Means</span>
            <span class="pill">Buyer Segmentation</span>
            <span class="pill">Investment Profiling</span>
            <span class="pill">Interactive Analytics</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR CONTROLS
# ============================================================

st.sidebar.markdown("## Intelligence Controls")
st.sidebar.caption("All charts and KPIs update with the active filters.")

if st.sidebar.button(" Reset All Filters", use_container_width=True):
    st.rerun()

countries = sorted(dashboard_data["country"].dropna().unique())
regions = sorted(dashboard_data["region"].dropna().unique())
purposes = sorted(dashboard_data["acquisition_purpose"].dropna().unique())
client_types = sorted(dashboard_data["client_type"].dropna().unique())

selected_country = st.sidebar.multiselect(" Country", countries)
selected_region = st.sidebar.multiselect(" Region", regions)
selected_purpose = st.sidebar.multiselect(" Acquisition Purpose", purposes)
selected_client_type = st.sidebar.multiselect(" Client Type", client_types)

filtered_data = dashboard_data.copy()

if selected_country:
    filtered_data = filtered_data[filtered_data["country"].isin(selected_country)]
if selected_region:
    filtered_data = filtered_data[filtered_data["region"].isin(selected_region)]
if selected_purpose:
    filtered_data = filtered_data[filtered_data["acquisition_purpose"].isin(selected_purpose)]
if selected_client_type:
    filtered_data = filtered_data[filtered_data["client_type"].isin(selected_client_type)]

st.sidebar.divider()
st.sidebar.metric("Filtered Buyers", f"{len(filtered_data):,}")
st.sidebar.caption(f"{len(filtered_data) / len(dashboard_data) * 100:.1f}% of total population")

if filtered_data.empty:
    st.warning("No buyers match the selected filters. Please adjust the filters.")
    st.stop()


# ============================================================
# EXECUTIVE KPI STRIP
# ============================================================

total_buyers = len(filtered_data)
number_of_segments = filtered_data["cluster"].nunique()
investment_buyers = filtered_data["acquisition_purpose"].eq("Investment").sum()
investment_percentage = investment_buyers / total_buyers * 100
avg_property_value = filtered_data["total_property_value"].mean()
avg_property_price = filtered_data["average_property_price"].mean()

section_header("Executive Overview", "Real-time KPIs based on the active dashboard filters.")

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    metric_card("Total Buyers", f"{total_buyers:,}", "Active population")
with k2:
    metric_card("Segments", f"{number_of_segments}", "ML-generated clusters")
with k3:
    metric_card("Investment Buyers", f"{investment_percentage:.1f}%", "Acquisition purpose")
with k4:
    metric_card("Avg Property Value", money(avg_property_value), "Per buyer")
with k5:
    metric_card("Avg Property Price", money(avg_property_price), "Per property")


# ============================================================
# MAIN TABS
# ============================================================

tab_overview, tab_behavior, tab_geo, tab_insights = st.tabs(
    [" Overview", " Buyer Behavior", " Geographic Intelligence", " Segment Intelligence"]
)


# ============================================================
# TAB 1 â€” OVERVIEW
# ============================================================

with tab_overview:
    section_header(
        "Buyer Segmentation Overview",
        "Understand how the filtered buyer population is distributed across ML segments.",
    )

    filtered_distribution = (
        filtered_data.groupby(["cluster", "segment_name"])
        .size()
        .reset_index(name="buyer_count")
    )
    filtered_distribution["percentage"] = (
        filtered_distribution["buyer_count"] / total_buyers * 100
    )

    col1, col2 = st.columns([1.25, 1])

    with col1:
        fig_distribution = px.bar(
            filtered_distribution,
            x="segment_name",
            y="buyer_count",
            color="segment_name",
            text="buyer_count",
            custom_data=["percentage"],
            title="Buyer Distribution by Segment",
        )
        fig_distribution.update_traces(
            hovertemplate="<b>%{x}</b><br>Buyers: %{y:,}<br>Share: %{customdata[0]:.1f}%<extra></extra>"
        )
        fig_distribution.update_layout(showlegend=False)
        st.plotly_chart(
            style_fig(fig_distribution, 410),
            use_container_width=True,
            key="overview_segment_distribution",
        )

    with col2:
        fig_donut = px.pie(
            filtered_distribution,
            names="segment_name",
            values="buyer_count",
            hole=.62,
            title="Segment Share",
        )
        fig_donut.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate="<b>%{label}</b><br>Buyers: %{value:,}<extra></extra>",
        )
        st.plotly_chart(
            style_fig(fig_donut, 410),
            use_container_width=True,
            key="overview_segment_donut",
        )

    section_header(
        "Property Profile Comparison",
        "Compare age, property count, value, price, floor area, and satisfaction across segments.",
    )

    property_profile = (
        filtered_data.groupby("segment_name")
        .agg(
            Average_Age=("age", "mean"),
            Property_Count=("property_count", "mean"),
            Total_Property_Value=("total_property_value", "mean"),
            Average_Property_Price=("average_property_price", "mean"),
            Maximum_Property_Price=("maximum_property_price", "mean"),
            Average_Floor_Area=("average_floor_area", "mean"),
            Satisfaction=("satisfaction_score", "mean"),
        )
        .reset_index()
    )

    display_property_profile = property_profile.copy()
    display_property_profile["Average_Age"] = display_property_profile["Average_Age"].round(1)
    display_property_profile["Property_Count"] = display_property_profile["Property_Count"].round(2)
    display_property_profile["Total_Property_Value"] = display_property_profile["Total_Property_Value"].round(0)
    display_property_profile["Average_Property_Price"] = display_property_profile["Average_Property_Price"].round(0)
    display_property_profile["Maximum_Property_Price"] = display_property_profile["Maximum_Property_Price"].round(0)
    display_property_profile["Average_Floor_Area"] = display_property_profile["Average_Floor_Area"].round(1)
    display_property_profile["Satisfaction"] = display_property_profile["Satisfaction"].round(2)

    st.dataframe(display_property_profile, use_container_width=True, hide_index=True)


# ============================================================
# TAB 2 â€” BUYER BEHAVIOR
# ============================================================

with tab_behavior:
    section_header(
        "Investor & Financing Behavior",
        "Explore acquisition purpose, loan behavior, and property-value characteristics.",
    )

    col1, col2 = st.columns(2)

    with col1:
        purpose_data = (
            filtered_data.groupby(["segment_name", "acquisition_purpose"])
            .size()
            .reset_index(name="buyer_count")
        )
        purpose_data["percentage"] = (
            purpose_data.groupby("segment_name")["buyer_count"]
            .transform(lambda x: x / x.sum() * 100)
        )

        fig_purpose = px.bar(
            purpose_data,
            x="segment_name",
            y="percentage",
            color="acquisition_purpose",
            barmode="group",
            text_auto=".1f",
            title="Home vs Investment Purpose",
        )
        st.plotly_chart(
            style_fig(fig_purpose),
            use_container_width=True,
            key="behavior_purpose",
        )

    with col2:
        loan_data = (
            filtered_data.groupby(["segment_name", "loan_applied"])
            .size()
            .reset_index(name="buyer_count")
        )
        loan_data["percentage"] = (
            loan_data.groupby("segment_name")["buyer_count"]
            .transform(lambda x: x / x.sum() * 100)
        )

        fig_loan = px.bar(
            loan_data,
            x="segment_name",
            y="percentage",
            color="loan_applied",
            barmode="group",
            text_auto=".1f",
            title="Loan Application Pattern",
        )
        st.plotly_chart(
            style_fig(fig_loan),
            use_container_width=True,
            key="behavior_loan",
        )

    section_header(
        "Dynamic Metric Explorer",
        "Change the metric below to interactively compare segments.",
    )

    behavior_metric = st.selectbox(
        "Analyze metric",
        [
            "total_property_value",
            "average_property_price",
            "maximum_property_price",
            "property_count",
            "average_floor_area",
            "age",
            "satisfaction_score",
        ],
        format_func=lambda x: x.replace("_", " ").title(),
        key="behavior_metric",
    )

    behavior_summary = (
        filtered_data.groupby("segment_name")[behavior_metric]
        .mean()
        .reset_index()
        .sort_values(behavior_metric, ascending=False)
    )

    fig_metric = px.bar(
        behavior_summary,
        x="segment_name",
        y=behavior_metric,
        color="segment_name",
        text_auto=".2s",
        title=f"Average {behavior_metric.replace('_', ' ').title()} by Segment",
    )
    fig_metric.update_layout(showlegend=False)

    st.plotly_chart(
        style_fig(fig_metric, 400),
        use_container_width=True,
        key="behavior_metric_chart",
    )


# ============================================================
# TAB 3 â€” GEOGRAPHIC INTELLIGENCE
# ============================================================

with tab_geo:
    section_header(
        "Geographic Buyer Intelligence",
        "Identify the countries and regions contributing the largest buyer populations.",
    )

    col1, col2 = st.columns(2)

    with col1:
        geo_country = (
            filtered_data.groupby("country")
            .size()
            .reset_index(name="buyer_count")
            .sort_values("buyer_count", ascending=False)
            .head(10)
        )
        fig_country = px.bar(
            geo_country,
            x="buyer_count",
            y="country",
            orientation="h",
            text="buyer_count",
            title="Top Countries by Buyer Count",
        )
        fig_country.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(
            style_fig(fig_country),
            use_container_width=True,
            key="geo_country",
        )

    with col2:
        geo_region = (
            filtered_data.groupby("region")
            .size()
            .reset_index(name="buyer_count")
            .sort_values("buyer_count", ascending=False)
            .head(10)
        )
        fig_region = px.bar(
            geo_region,
            x="buyer_count",
            y="region",
            orientation="h",
            text="buyer_count",
            title="Top Regions by Buyer Count",
        )
        fig_region.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(
            style_fig(fig_region),
            use_container_width=True,
            key="geo_region",
        )

    section_header(
        "Segment Distribution by Country",
        "Compare the composition of buyer segments across countries.",
    )

    country_cluster = (
        filtered_data.groupby(["country", "segment_name"])
        .size()
        .reset_index(name="buyer_count")
    )

    top_countries = filtered_data["country"].value_counts().head(12).index
    country_cluster = country_cluster[country_cluster["country"].isin(top_countries)]

    fig_country_cluster = px.bar(
        country_cluster,
        x="country",
        y="buyer_count",
        color="segment_name",
        barmode="stack",
        title="Buyer Segment Composition by Country",
    )

    st.plotly_chart(
        style_fig(fig_country_cluster, 450),
        use_container_width=True,
        key="geo_segment_country",
    )


# ============================================================
# TAB 4 â€” SEGMENT INTELLIGENCE
# ============================================================

with tab_insights:
    section_header(
        "Segment Intelligence",
        "Select a cluster to inspect its descriptive characteristics and behavior.",
    )

    segment_options = (
        filtered_data[["cluster", "segment_name"]]
        .drop_duplicates()
        .sort_values("cluster")
    )

    selected_cluster = st.selectbox(
        "Select Buyer Segment",
        options=segment_options["cluster"].tolist(),
        format_func=lambda x: segment_labels.get(x, f"Cluster {x}"),
        key="selected_cluster",
    )

    selected_segment = filtered_data[filtered_data["cluster"] == selected_cluster]
    selected_name = segment_labels.get(selected_cluster, f"Cluster {selected_cluster}")

    st.markdown(
        f"""
        <div class="insight-box">
            <div style="font-size:1.35rem;font-weight:800;color:#f8fafc;">{selected_name}</div>
            <div style="color:#94a3b8;margin-top:5px;">
                Cluster {selected_cluster} â€¢ {len(selected_segment):,} buyers in current filter
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    s1, s2, s3, s4 = st.columns(4)

    with s1:
        metric_card("Buyers", f"{len(selected_segment):,}", "Selected segment")
    with s2:
        metric_card("Avg Properties", f"{selected_segment['property_count'].mean():.2f}", "Properties per buyer")
    with s3:
        metric_card("Avg Property Price", money(selected_segment["average_property_price"].mean()), "Average transaction price")
    with s4:
        metric_card("Avg Total Value", money(selected_segment["total_property_value"].mean()), "Portfolio value proxy")

    avg_age = selected_segment["age"].mean()
    avg_satisfaction = selected_segment["satisfaction_score"].mean()
    investment_share = selected_segment["acquisition_purpose"].eq("Investment").mean() * 100
    loan_share = selected_segment["loan_applied"].eq("Yes").mean() * 100
    top_country = selected_segment["country"].value_counts().idxmax()
    top_region = selected_segment["region"].value_counts().idxmax()

    c1, c2 = st.columns(2)

    with c1:
        st.markdown(
            f"""
            <div class="insight-box">
                <b>ðŸ‘¤ Demographic & Behavior</b><br><br>
                Average Age: <b>{avg_age:.1f}</b> years<br>
                Satisfaction: <b>{avg_satisfaction:.2f}/5</b><br>
                Investment Purpose: <b>{investment_share:.1f}%</b><br>
                Loan Applied: <b>{loan_share:.1f}%</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="insight-box">
                <b>ðŸ“ Geographic & Property Profile</b><br><br>
                Top Country: <b>{top_country}</b><br>
                Top Region: <b>{top_region}</b><br>
                Avg Floor Area: <b>{selected_segment['average_floor_area'].mean():,.1f}</b> sqft<br>
                Avg Maximum Price: <b>{money(selected_segment['maximum_property_price'].mean())}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    section_header(
        "Segment Composition",
        "Inspect acquisition purpose and client type for the selected segment.",
    )

    detail_col1, detail_col2 = st.columns(2)

    with detail_col1:
        purpose_segment = selected_segment["acquisition_purpose"].value_counts().reset_index()
        purpose_segment.columns = ["acquisition_purpose", "buyer_count"]
        fig_selected_purpose = px.pie(
            purpose_segment,
            names="acquisition_purpose",
            values="buyer_count",
            hole=.55,
            title="Acquisition Purpose",
        )
        st.plotly_chart(
            style_fig(fig_selected_purpose, 350),
            use_container_width=True,
            key="insight_purpose",
        )

    with detail_col2:
        client_segment = selected_segment["client_type"].value_counts().reset_index()
        client_segment.columns = ["client_type", "buyer_count"]
        fig_selected_client = px.pie(
            client_segment,
            names="client_type",
            values="buyer_count",
            hole=.55,
            title="Client Type",
        )
        st.plotly_chart(
            style_fig(fig_selected_client, 350),
            use_container_width=True,
            key="insight_client",
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <b>Real Estate Buyer Intelligence Dashboard</b><br>
        Machine Learning Based Buyer Segmentation & Investment Profiling
        <br><br>
        Data Cleaning â†’ Feature Engineering â†’ One-Hot Encoding â†’
        Scaling â†’ K-Means Clustering â†’ Cluster Interpretation
    </div>
    """,
    unsafe_allow_html=True,
)
