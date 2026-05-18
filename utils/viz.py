import pandas as pd
import plotly.express as px
import streamlit as st

HIGH_DI_THRESHOLD = 0.67
GROUP_LABELS = {
    "_SEX": "Sex",
    "GENHLTH": "General Health",
    "EDUCA": "Education Level",
}


def _empty_state(df):
    if not df.empty:
        return False
    st.warning(
        "No responses match the current filters. Broaden the sidebar selections to restore charts.",
        icon="⚠️",
    )
    return True


def _safe_mean(series):
    return 0 if series.empty else series.mean()


def overview_dashboard(df, overall_df):
    st.subheader("At-a-glance summary")
    if _empty_state(df):
        return

    response_count = len(df)
    mean_di = df["DI"].mean()
    median_di = df["DI"].median()
    high_di_share = (df["DI"] >= HIGH_DI_THRESHOLD).mean() * 100
    state_count = df["_STATE_ABV"].nunique(dropna=True)
    overall_mean = _safe_mean(overall_df["DI"])
    delta = mean_di - overall_mean

    metric_cols = st.columns(5)
    metric_cols[0].metric("Filtered responses", f"{response_count:,}")
    metric_cols[1].metric("Mean DI", f"{mean_di:.2f}", f"{delta:+.2f} vs full sample")
    metric_cols[2].metric("Median DI", f"{median_di:.2f}")
    metric_cols[3].metric("High-DI share", f"{high_di_share:.1f}%")
    metric_cols[4].metric("States represented", f"{state_count:,}")

    st.markdown("### What stands out")
    col1, col2 = st.columns([1.2, 1])

    with col1:
        summary = df["DI"].describe(percentiles=[0.25, 0.5, 0.75]).rename(
            {
                "count": "Responses",
                "mean": "Mean",
                "std": "Standard deviation",
                "min": "Minimum",
                "25%": "25th percentile",
                "50%": "Median",
                "75%": "75th percentile",
                "max": "Maximum",
            }
        )
        st.dataframe(
            summary.to_frame("Value").style.format("{:.3f}"),
            use_container_width=True,
        )

    with col2:
        st.markdown(
            """
            <div class="section-card">
                <strong>Interpretation guide</strong>
                <p class="small-note">
                    DI values are normalized from 0 to 1. Higher values indicate more depression-related
                    risk indicators in the selected responses. Compare groups directionally and watch the
                    filtered response count before drawing conclusions.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def histogram_and_summary(df, overall_df=None):
    st.subheader("Depression Index distribution")
    if _empty_state(df):
        return

    col1, col2 = st.columns([3, 1.35])

    with col1:
        fig = px.histogram(
            df,
            x="DI",
            nbins=25,
            marginal="box",
            title="Distribution of Depression Index",
            labels={"DI": "Depression Index"},
            color_discrete_sequence=["#4f46e5"],
        )
        fig.add_vline(
            x=df["DI"].mean(),
            line_dash="dash",
            line_color="#dc2626",
            annotation_text="Mean",
        )
        fig.add_vline(
            x=df["DI"].median(),
            line_dash="dot",
            line_color="#059669",
            annotation_text="Median",
        )
        fig.update_layout(margin=dict(t=50, r=10, l=10, b=40), bargap=0.05)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Summary statistics")
        st.metric("Filtered responses", f"{len(df):,}")
        st.metric("Mean DI", f"{df['DI'].mean():.2f}")
        st.metric("Median DI", f"{df['DI'].median():.2f}")
        st.metric("High-DI share", f"{(df['DI'] >= HIGH_DI_THRESHOLD).mean() * 100:.1f}%")
        if overall_df is not None and not overall_df.empty:
            st.caption(f"Full-sample mean DI: {overall_df['DI'].mean():.2f}")


def state_choropleth(df):
    st.subheader("Average Depression Index by state")
    if _empty_state(df):
        return

    state_avg = (
        df.dropna(subset=["_STATE_ABV"])
        .groupby("_STATE_ABV", as_index=False)
        .agg(mean_di=("DI", "mean"), responses=("DI", "size"))
    )

    if state_avg.empty:
        st.warning("No state-level data is available for the current filters.", icon="⚠️")
        return

    fig = px.choropleth(
        state_avg,
        locations="_STATE_ABV",
        locationmode="USA-states",
        color="mean_di",
        scope="usa",
        color_continuous_scale="Viridis",
        labels={"mean_di": "Mean DI", "responses": "Responses"},
        hover_data={"_STATE_ABV": True, "mean_di": ":.3f", "responses": ":,"},
        title="State-level Depression Index in the filtered sample",
    )
    fig.update_layout(margin=dict(t=50, r=20, l=20, b=20))
    st.plotly_chart(fig, use_container_width=True)


def state_rankings(df):
    st.markdown("### State rankings")
    if _empty_state(df):
        return

    state_avg = (
        df.dropna(subset=["_STATE_ABV"])
        .groupby("_STATE_ABV", as_index=False)
        .agg(mean_di=("DI", "mean"), median_di=("DI", "median"), responses=("DI", "size"))
        .sort_values("mean_di", ascending=False)
    )

    if state_avg.empty:
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Highest average DI")
        st.dataframe(
            state_avg.head(10).style.format({"mean_di": "{:.3f}", "median_di": "{:.3f}", "responses": "{:,}"}),
            use_container_width=True,
            hide_index=True,
        )
    with col2:
        st.markdown("#### Lowest average DI")
        st.dataframe(
            state_avg.tail(10).sort_values("mean_di").style.format(
                {"mean_di": "{:.3f}", "median_di": "{:.3f}", "responses": "{:,}"}
            ),
            use_container_width=True,
            hide_index=True,
        )

    st.caption("Rankings are based on filtered rows only. Small response counts can make state averages unstable.")


def group_comparison(df):
    st.subheader("Compare Depression Index across respondent groups")
    if _empty_state(df):
        return

    group_var = st.selectbox(
        "Select grouping variable",
        options=list(GROUP_LABELS),
        format_func=lambda x: GROUP_LABELS[x],
    )
    label = GROUP_LABELS[group_var]

    grouped = (
        df.groupby(group_var, as_index=False)
        .agg(mean_di=("DI", "mean"), median_di=("DI", "median"), responses=("DI", "size"))
        .sort_values("mean_di", ascending=False)
    )

    chart_col, table_col = st.columns([2.2, 1])
    with chart_col:
        fig = px.box(
            df,
            x=group_var,
            y="DI",
            color=group_var,
            title=f"Depression Index by {label}",
            labels={"DI": "Depression Index", group_var: label},
            points=False,
        )
        fig.update_layout(showlegend=False, margin=dict(t=50, r=10, l=10, b=40))
        st.plotly_chart(fig, use_container_width=True)

    with table_col:
        st.markdown(f"#### {label} summary")
        st.dataframe(
            grouped.style.format({"mean_di": "{:.3f}", "median_di": "{:.3f}", "responses": "{:,}"}),
            use_container_width=True,
            hide_index=True,
        )

    if {"GENHLTH", "EDUCA"}.issubset(df.columns):
        st.markdown("### Heatmap: education by general health")
        heatmap_df = df.pivot_table(
            index="GENHLTH",
            columns="EDUCA",
            values="DI",
            aggfunc="mean",
            observed=False,
        )
        fig = px.imshow(
            heatmap_df,
            aspect="auto",
            color_continuous_scale="Viridis",
            labels=dict(color="Mean DI", x="Education Level", y="General Health"),
            title="Mean DI across education and general-health groups",
        )
        fig.update_layout(margin=dict(t=50, r=10, l=10, b=40))
        st.plotly_chart(fig, use_container_width=True)


def methodology_section(impute_method):
    st.subheader("Methodology and data notes")

    st.markdown(
        """
        This dashboard uses selected variables from the 2022 Behavioral Risk Factor Surveillance System (BRFSS)
        to build an exploratory **Depression Index (DI)**. The score is designed for pattern discovery and group
        comparison, not individual screening or diagnosis.
        """
    )

    st.markdown("### Index components")
    components = pd.DataFrame(
        [
            ("MENTHLTH", "Days mental health was not good", 8),
            ("POORHLTH", "Days poor health limited usual activities", 5),
            ("LSATISFY", "Life satisfaction", 8),
            ("EMTSUPRT", "Emotional/social support", 3),
            ("SDHISOLT", "Social isolation", 7),
            ("SDHSTRE1", "Stress", 3),
            ("ADDEPEV3", "Ever told depressive disorder", 10),
        ],
        columns=["Variable", "Description", "Weight"],
    )
    st.dataframe(components, use_container_width=True, hide_index=True)

    st.markdown("### Processing steps")
    st.markdown(
        f"""
        1. Invalid/refused/don't-know response codes are converted to missing values.
        2. Valid categorical responses are mapped into readable labels for filters.
        3. Missing numeric and ordinal DI components are handled with the selected strategy: **{impute_method}**.
        4. Life satisfaction, social isolation, and stress are directionally adjusted so higher values align with
           greater depression-related risk.
        5. Continuous components are min-max scaled and combined with the listed weights.
        6. The final DI is normalized from **0** to **1**.
        """
    )

    st.warning(
        "Limitations: BRFSS is self-reported survey data, the deployed app uses a sample for performance, "
        "and the DI is an exploratory constructed measure rather than a validated clinical instrument.",
        icon="⚠️",
    )


def download_csv_section(df):
    st.subheader("Download filtered data")
    if _empty_state(df):
        return

    st.markdown("Preview the filtered dataset before generating a CSV export.")
    preview_cols = ["DI", "_SEX", "GENHLTH", "EDUCA", "_STATE_ABV"]
    available_cols = [col for col in preview_cols if col in df.columns]
    st.dataframe(df[available_cols].head(100), use_container_width=True, hide_index=True)

    if "csv_ready" not in st.session_state:
        st.session_state["csv_ready"] = False

    if not st.session_state["csv_ready"]:
        if st.button("📥 Generate CSV"):
            st.session_state["csv_ready"] = True
            st.rerun()
    else:
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.success("CSV is ready.")
        st.download_button(
            label="⬇️ Download filtered CSV",
            data=csv_data,
            file_name="brfss_filtered_data.csv",
            mime="text/csv",
        )
