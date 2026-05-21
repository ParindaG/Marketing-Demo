import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "marketing_data.xlsx"


def load_data() -> pd.DataFrame:
    if DATA_PATH.exists():
        df = pd.read_excel(DATA_PATH)
        df["CTR"] = pd.to_numeric(df["CTR"], errors="coerce")
        df["CPA"] = pd.to_numeric(df["CPA"], errors="coerce")
        df["ROAS"] = pd.to_numeric(df["ROAS"], errors="coerce")
        return df
    return pd.DataFrame()


def get_underperforming_segments(df: pd.DataFrame) -> pd.DataFrame:
    segment_summary = (
        df.groupby("Audience Segment")
        .agg(
            Campaigns=("Campaign ID", "nunique"),
            Spend=("Spend ($)", "sum"),
            Impressions=("Impressions", "sum"),
            Clicks=("Clicks", "sum"),
            Conversions=("Conversions", "sum"),
            CTR=("CTR", "mean"),
            CPA=("CPA", "mean"),
            ROAS=("ROAS", "mean"),
        )
        .reset_index()
    )
    segment_summary["CTR"] = segment_summary["CTR"].round(2)
    segment_summary["CPA"] = segment_summary["CPA"].round(2)
    segment_summary["ROAS"] = segment_summary["ROAS"].round(2)
    segment_summary["Underperforming"] = (
        (segment_summary["CPA"] > 50) | (segment_summary["CTR"] < 0.5)
    )
    return segment_summary


def render_dashboard(df: pd.DataFrame) -> None:
    st.header("Campaign Dashboard")
    st.markdown(
        "This dashboard shows the marketing data the agent is observing in real time."
    )
    st.write(
        "The agent monitors campaign spend, conversions, CTR, CPA, and ROAS across platforms."
    )

    if df.empty:
        st.warning("No dataset found. Run `python data/generate_data.py` to create the dataset.")
        return

    platform_summary = (
        df.groupby("Platform")
        .agg(
            Spend=("Spend ($)", "sum"),
            Conversions=("Conversions", "sum"),
            CPA=("CPA", "mean"),
            CTR=("CTR", "mean"),
            ROAS=("ROAS", "mean"),
        )
        .reset_index()
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Spend", f"${df['Spend ($)'].sum():,.0f}")
    col2.metric("Total Conversions", f"{df['Conversions'].sum():,}")
    col3.metric("Avg CPA", f"${df['CPA'].mean():.2f}")

    st.markdown("---")
    chart_col1, chart_col2 = st.columns([2, 1])

    spend_conv_chart = px.scatter(
        df,
        x="Spend ($)",
        y="Conversions",
        color="Platform",
        hover_data=["Audience Segment", "Ad Creative Name", "CPA", "CTR"],
        title="Spend vs Conversions by Platform",
        labels={"Spend ($)": "Spend ($)", "Conversions": "Conversions"},
    )
    spend_conv_chart.update_layout(height=520, legend_title_text="Platform")

    cpa_platform_chart = px.bar(
        platform_summary,
        x="Platform",
        y="CPA",
        color="Platform",
        title="Average CPA by Platform",
        labels={"CPA": "Average CPA ($)"},
    )
    cpa_platform_chart.update_layout(showlegend=False, height=520)

    chart_col1.plotly_chart(spend_conv_chart, use_container_width=True)
    chart_col2.plotly_chart(cpa_platform_chart, use_container_width=True)

    st.markdown("### Most Valuable Segments")
    segment_summary = get_underperforming_segments(df)
    st.dataframe(
        segment_summary.sort_values(by=["Conversions", "ROAS"], ascending=[False, False]).style.format(
            {"Spend": "${:,.0f}", "CPA": "${:,.2f}", "ROAS": "{:.2f}", "CTR": "{:.2f}%"}
        )
    )


def render_anomaly_detection(df: pd.DataFrame) -> None:
    st.header("Anomaly Detection")
    st.markdown(
        "The agent scans campaign performance and flags segments with unusually high CPA or low CTR."
    )
    st.info("Segments with CPA > $50 or CTR < 0.5% are highlighted as underperformers.")

    if df.empty:
        st.warning("No dataset found. Run `python data/generate_data.py` to create the dataset.")
        return

    segment_summary = get_underperforming_segments(df)
    underperformers = segment_summary[segment_summary["Underperforming"]].copy()
    top_performers = segment_summary[~segment_summary["Underperforming"]].copy()

    st.markdown("### Underperforming Audience Segments")
    if underperformers.empty:
        st.success("No underperforming segments detected at this threshold.")
    else:
        st.dataframe(
            underperformers.sort_values(by=["CPA", "CTR"], ascending=[False, True]).style.apply(
                lambda row: [
                    "background-color: #ffdddd" if row["Underperforming"] else ""
                    for _ in row
                ],
                axis=1,
            ).format(
                {"Spend": "${:,.0f}", "CPA": "${:,.2f}", "ROAS": "{:.2f}", "CTR": "{:.2f}%"}
            )
        )

    st.markdown("### Worst Offenders")
    col1, col2, col3 = st.columns(3)
    if not underperformers.empty:
        worst_cpa = underperformers.sort_values("CPA", ascending=False).iloc[0]
        worst_ctr = underperformers.sort_values("CTR", ascending=True).iloc[0]
        worst_cpa_text = f"{worst_cpa['Audience Segment']} (${worst_cpa['CPA']:.2f})"
        worst_ctr_text = f"{worst_ctr['Audience Segment']} ({worst_ctr['CTR']:.2f}%)"
        col1.metric("Underperforming Segments", len(underperformers))
        col2.metric("Highest CPA", worst_cpa_text)
        col3.metric("Lowest CTR", worst_ctr_text)
    else:
        col1.metric("Underperforming Segments", 0)
        col2.metric("Highest CPA", "N/A")
        col3.metric("Lowest CTR", "N/A")

    with st.expander("See full campaign table"):
        st.dataframe(df)


def build_copy_variants(segment: str) -> dict:
    analysis = (
        f"The audience segment '{segment}' is underperforming because its current creative is not matching intent. "
        "CTR is low and CPA is high, which suggests the message is not resonating with their motivations. "
        "The agent will refocus the copy around a stronger value proposition and clearer action."
    )

    variants = {
        "Variant 1": {
            "Headline": f"Unlock the best offers for {segment} today",
            "Primary Text": (
                "Stop letting outdated creative waste budget. "
                "Discover tailored experiences, smarter results, and an easier way to convert your audience now."
            ),
        },
        "Variant 2": {
            "Headline": f"Why {segment} are choosing smarter campaigns",
            "Primary Text": (
                "Move from noise to relevance with messaging that speaks directly to their lifestyle, priorities, and next action. "
                "Test this version for a cleaner path to conversions."
            ),
        },
        "Variant 3": {
            "Headline": f"Boost engagement with a more relevant message for {segment}",
            "Primary Text": (
                "This creative emphasizes immediate benefits and clarity, reducing friction and making the offer feel more personalized. "
                "Pair it with strong social proof and a clear CTA."
            ),
        },
    }

    return {"analysis": analysis, "variants": variants}


def render_creative_optimization(df: pd.DataFrame) -> None:
    st.header("Agentic Creative Optimization")
    st.markdown(
        "The agent examines underperforming segments and recommends new ad copy designed to improve CTR and lower CPA."
    )
    st.write(
        "Select a flagged audience segment, then run the AI agent to simulate a high-impact creative refresh."
    )

    if df.empty:
        st.warning("No dataset found. Run `python data/generate_data.py` to create the dataset.")
        return

    underperformers = get_underperforming_segments(df)
    bad_segments = underperformers[underperformers["Underperforming"]]["Audience Segment"].tolist()

    if not bad_segments:
        st.success("No underperforming segments are currently flagged.")
        return

    selected_segment = st.selectbox("Choose an underperforming segment", bad_segments)
    run_agent = st.button("Run AI Agent")

    if run_agent:
        with st.spinner("Analyzing performance and crafting optimized copy..."):
            result = build_copy_variants(selected_segment)

        st.subheader("Agent Analysis")
        st.info(result["analysis"])

        st.subheader("Optimized Ad Copy Variants")
        for variant_name, creative in result["variants"].items():
            with st.container():
                st.markdown(f"**{variant_name}**")
                st.write(f"**Headline:** {creative['Headline']}")
                st.write(f"**Primary Text:** {creative['Primary Text']}")
                st.markdown("---")


def render_budget_reallocation(df: pd.DataFrame) -> None:
    st.header("Budget Reallocation Engine")
    st.markdown(
        "The agent recommends shifting budget away from underperformers and toward the highest-performing segments."
    )
    st.write(
        "This page visualizes the current allocation and a recommended budget shift to maximize conversions."    
    )

    if df.empty:
        st.warning("No dataset found. Run `python data/generate_data.py` to create the dataset.")
        return

    segment_summary = get_underperforming_segments(df)
    underperformers = segment_summary[segment_summary["Underperforming"]].copy()
    top_segments = segment_summary[~segment_summary["Underperforming"]].nlargest(3, "ROAS").copy()

    if underperformers.empty or top_segments.empty:
        st.warning("Not enough data to recommend a reallocation strategy.")
        return

    budget_to_shift = underperformers["Spend"].sum() * 0.20
    shift_per_top = budget_to_shift / len(top_segments)

    current_allocation = segment_summary.sort_values("Spend", ascending=False).head(6)
    recommended_allocation = current_allocation.copy()

    recommended_allocation["Spend"] = recommended_allocation.apply(
        lambda row: row["Spend"] - row["Spend"] * 0.2
        if row["Audience Segment"] in underperformers["Audience Segment"].tolist()
        else row["Spend"],
        axis=1,
    )
    recommended_allocation.loc[recommended_allocation["Audience Segment"].isin(top_segments["Audience Segment"]), "Spend"] += shift_per_top

    projected_increase = budget_to_shift * 0.25
    projected_conversions = df["Conversions"].sum() + projected_increase

    col_current, col_recommended = st.columns(2)
    with col_current:
        st.subheader("Current Budget Allocation")
        st.dataframe(
            current_allocation.style.format(
                {"Spend": "${:,.0f}", "CPA": "${:,.2f}", "ROAS": "{:.2f}", "CTR": "{:.2f}%"}
            )
        )

    with col_recommended:
        st.subheader("Agent Recommended Allocation")
        st.dataframe(
            recommended_allocation.style.format(
                {"Spend": "${:,.0f}", "CPA": "${:,.2f}", "ROAS": "{:.2f}", "CTR": "{:.2f}%"}
            )
        )

    st.markdown("### Projection")
    st.metric("Budget shifted", f"${budget_to_shift:,.0f}")
    st.metric("Projected incremental conversions", f"{projected_increase:,.0f}")
    st.metric("Estimated total conversions", f"{projected_conversions:,.0f}")

    st.markdown(
        "The agent moves 20% of spend away from flagged underperformers and reallocates it to the top 3 performing segments, projecting a modest conversion gain."
    )


def main() -> None:
    st.set_page_config(
        page_title="Agentic Campaign Optimization Engine",
        layout="wide",
        page_icon="🚀",
    )

    st.title("Agentic Campaign Optimization Engine")
    st.markdown(
        "A workshop app demonstrating how an AI agent can monitor campaigns, detect issues, optimize creative, and reallocate budget."
    )

    df = load_data()

    page = st.sidebar.radio(
        "Choose a page",
        [
            "Campaign Dashboard",
            "Anomaly Detection",
            "Agentic Creative Optimization",
            "Budget Reallocation Engine",
        ],
    )

    if page == "Campaign Dashboard":
        render_dashboard(df)
    elif page == "Anomaly Detection":
        render_anomaly_detection(df)
    elif page == "Agentic Creative Optimization":
        render_creative_optimization(df)
    elif page == "Budget Reallocation Engine":
        render_budget_reallocation(df)


if __name__ == "__main__":
    main()
