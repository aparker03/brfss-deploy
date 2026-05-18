import streamlit as st

from utils.clean import process_di_data
from utils.load import load_data
from utils.ui import apply_filters, configure_page, footer, sidebar_filters
from utils.viz import (
    download_csv_section,
    group_comparison,
    histogram_and_summary,
    methodology_section,
    overview_dashboard,
    state_choropleth,
    state_rankings,
)

# === CONFIGURE PAGE ===
configure_page()

# === LOAD AND PROCESS DATA ===
df_raw = load_data()
impute_method, sex, hlth, educ = sidebar_filters(df_raw)
df_processed = process_di_data(df_raw, impute_method)
filtered = apply_filters(df_processed, sex, hlth, educ)

# === HERO ===
st.markdown(
    """
    <section class="hero">
        <p class="eyebrow">BRFSS 2022 • Mental health indicators • Interactive public-health dashboard</p>
        <h1>BRFSS Depression Index Explorer</h1>
        <p class="hero-copy">
            Explore depression-related patterns across U.S. respondents using a custom index built from
            mental-health days, poor-health days, life satisfaction, emotional support, social isolation,
            stress, and prior depressive-disorder diagnosis.
        </p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.info(
    "This deployed version uses a sampled subset of the 2022 BRFSS dataset to improve load time. "
    "Use the filters in the sidebar to compare respondent groups, and interpret small filtered samples cautiously.",
    icon="ℹ️",
)

with st.expander("How to read the Depression Index", expanded=False):
    st.markdown(
        """
        The **Depression Index (DI)** is an exploratory score normalized from **0 to 1**, where higher values
        indicate a greater concentration of depression-related risk indicators in the selected BRFSS responses.
        It is useful for comparing patterns across groups, but it is **not a clinical diagnosis**.
        """
    )

# === TABS ===
tab_overview, tab_distribution, tab_geo, tab_groups, tab_methodology, tab_download = st.tabs(
    [
        "🏠 Overview",
        "📊 Distribution",
        "🗺️ Geography",
        "👥 Demographics",
        "📘 Methodology",
        "📥 Download",
    ]
)

with tab_overview:
    overview_dashboard(filtered, df_processed)

with tab_distribution:
    histogram_and_summary(filtered, df_processed)

with tab_geo:
    state_choropleth(filtered)
    state_rankings(filtered)

with tab_groups:
    group_comparison(filtered)

with tab_methodology:
    methodology_section(impute_method)

with tab_download:
    download_csv_section(filtered)

# === FOOTER ===
footer(impute_method)
