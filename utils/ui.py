import streamlit as st


def configure_page():
    st.set_page_config(
        page_title="BRFSS Depression Index Explorer",
        page_icon="🧠",
        layout="wide",
    )
    if "csv_ready" not in st.session_state:
        st.session_state["csv_ready"] = False

    st.markdown(
        """
        <style>
        :root {
            --accent: #4f46e5;
            --accent-soft: #eef2ff;
            --ink: #111827;
            --muted: #6b7280;
            --card: #ffffff;
            --border: #e5e7eb;
        }
        .hero {
            padding: 2rem 2rem 1.75rem;
            margin-bottom: 1rem;
            border: 1px solid var(--border);
            border-radius: 1.25rem;
            background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 52%, #ecfeff 100%);
            box-shadow: 0 18px 45px rgba(79, 70, 229, 0.08);
        }
        .hero h1 {
            color: var(--ink);
            font-size: clamp(2rem, 5vw, 3.5rem);
            line-height: 1.05;
            margin: 0.15rem 0 0.75rem;
        }
        .hero-copy {
            color: #374151;
            font-size: 1.08rem;
            max-width: 58rem;
            margin: 0;
        }
        .eyebrow {
            color: var(--accent);
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            margin-bottom: 0.35rem;
            text-transform: uppercase;
        }
        .section-card {
            border: 1px solid var(--border);
            border-radius: 1rem;
            padding: 1.1rem 1.2rem;
            background: var(--card);
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetric"] {
            border: 1px solid var(--border);
            border-radius: 1rem;
            padding: 1rem;
            background: #ffffff;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetric"] label {
            color: var(--muted);
        }
        .small-note {
            color: var(--muted);
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_filters(df):
    st.sidebar.header("Explore responses")
    st.sidebar.caption("Adjust filters to update every chart and download in real time.")

    impute_method = st.sidebar.selectbox(
        "Missing-data strategy",
        options=["median", "mean", "mode", "zero", "none"],
        index=0,
        help="Controls how missing values in DI component variables are handled before the index is calculated.",
    )

    st.sidebar.divider()

    sex = st.sidebar.selectbox("Sex", ["All"] + sorted(df["_SEX"].dropna().unique()))
    hlth = st.sidebar.selectbox("General health", ["All"] + sorted(df["GENHLTH"].dropna().unique()))
    educ = st.sidebar.selectbox("Education level", ["All"] + sorted(df["EDUCA"].dropna().unique()))

    st.sidebar.divider()
    st.sidebar.caption(
        "Tip: if a chart looks sparse, broaden one or more filters to increase the filtered sample size."
    )

    return impute_method, sex, hlth, educ


def apply_filters(df, sex, hlth, educ):
    filtered = df.copy()
    if sex != "All":
        filtered = filtered[filtered["_SEX"] == sex]
    if hlth != "All":
        filtered = filtered[filtered["GENHLTH"] == hlth]
    if educ != "All":
        filtered = filtered[filtered["EDUCA"] == educ]
    return filtered


def footer(impute_method):
    st.markdown("---")
    st.caption(
        f"Built by Alexis Parker · BRFSS 2022 · Current imputation method: **{impute_method.capitalize()}** · "
        "Exploratory analysis only, not a diagnostic tool."
    )
