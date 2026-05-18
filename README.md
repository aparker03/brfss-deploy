## BRFSS Depression Index Explorer

[![Streamlit App](https://img.shields.io/badge/launch-app-brightgreen)](https://state-of-mind.streamlit.app/)

An interactive Streamlit dashboard for exploring depression-related health patterns in the United States using the 2022 Behavioral Risk Factor Surveillance System (BRFSS). The app builds a custom **Depression Index (DI)** from selected mental-health, social-support, and self-reported-health variables, then lets users filter, compare, map, interpret, and export results.

## Live App

Access the deployed application here: [state-of-mind.streamlit.app](https://state-of-mind.streamlit.app/)

> **Note:** The deployed version of this app uses a sampled subset of the full 2022 BRFSS dataset to optimize performance on Streamlit Cloud. For full-data exploration, set `BRFSS_USE_SAMPLE=false` and run the app locally.

## What's New

This version upgrades the original dashboard into a more polished, portfolio-ready public-health explorer:

- **Modern landing section:** A redesigned hero area introduces the dataset, purpose, and interpretation context.
- **At-a-glance analytics:** Metric cards summarize filtered responses, mean DI, median DI, high-DI share, and states represented.
- **Richer distribution view:** The histogram now includes a box marginal plus mean and median reference lines.
- **Improved geography view:** The choropleth includes response counts in hover data and is paired with highest/lowest state ranking tables.
- **Demographic comparison tools:** Users can compare DI by sex, general health, or education level and inspect summary tables.
- **Heatmap analysis:** A demographic heatmap highlights how mean DI varies across education and general-health groups.
- **Methodology tab:** The app explains DI components, weights, processing steps, imputation, normalization, and limitations.
- **Safer empty states:** Charts now show clear guidance when filters produce no matching records.
- **Data preview before export:** The download tab lets users inspect filtered rows before generating a CSV.
- **Deployment cleanup:** Streamlit theme settings, environment-based sample/full-data switching, and source-control hygiene are included.

## Features

- **Custom Depression Index (DI):** A weighted score built on seven variables including mental-health days, poor-health days, life satisfaction, social support, social isolation, stress, and depressive-disorder diagnosis.
- **Live filtering:** Adjust sex, general health, education level, and imputation strategy to update visuals and statistics in real time.
- **Visualizations:**
  - Overview metric cards and summary statistics
  - Histogram with mean and median markers
  - U.S. choropleth map of average DI by state
  - State ranking tables
  - Boxplots comparing DI across demographic groups
  - Education-by-health heatmap
- **Methodology documentation:** Built-in explanation of variables, weights, transformations, and limitations.
- **CSV download:** Export filtered data for additional analysis.

## Installation

To run the app locally, follow these steps:

1. **Clone the repository:**

    ```bash
    git clone https://github.com/aparker03/brfss-deploy.git
    cd brfss-deploy
    ```

2. **Create and activate a virtual environment:**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use venv\Scripts\activate
    ```

3. **Install the required dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4. **Run the app:**

    ```bash
    streamlit run brfss_app.py
    ```

The app will open in your browser at `http://localhost:8501`.

## Use the Full Dataset Locally

The app uses the sample dataset by default for faster loading. To use the full dataset locally or in deployment, set this environment variable before launching Streamlit:

```bash
export BRFSS_USE_SAMPLE=false
streamlit run brfss_app.py
```

On Windows PowerShell:

```powershell
$env:BRFSS_USE_SAMPLE = "false"
streamlit run brfss_app.py
```

## Usage

Once the app is running, use the sidebar to choose:

- **Missing-data strategy:** Median, mean, mode, zero, or none.
- **Sex:** Male, Female, or All.
- **General health:** Excellent through Poor, or All.
- **Education level:** Kindergarten-only through College Graduate, or All.

Then explore the dashboard tabs:

1. **Overview:** High-level metrics and distribution summary.
2. **Distribution:** Histogram, box marginal, mean marker, median marker, and core statistics.
3. **Geography:** State-level choropleth and state ranking tables.
4. **Demographics:** Group comparison chart, demographic summary table, and heatmap.
5. **Methodology:** DI variable definitions, weights, processing notes, and limitations.
6. **Download:** Preview and export filtered data as CSV.

## Project Structure

The repository is organized to support modular, maintainable development:

- `brfss_app.py` — Main Streamlit app script and tab layout.
- `requirements.txt` — Python dependencies.
- `README.md` — Project overview and usage.
- `.streamlit/config.toml` — Streamlit theme configuration.
- `utils/` — Modular app components.
  - `__init__.py`
  - `load.py` — Loads remote BRFSS data, validates required columns, and maps filter labels.
  - `clean.py` — Data cleaning, imputation, state mapping, and DI computation.
  - `ui.py` — Page configuration, custom styling, sidebar filters, and footer.
  - `viz.py` — Overview cards, visualizations, methodology content, empty states, and download UI.

## Important Limitations

- The Depression Index is an exploratory constructed measure, not a validated diagnostic instrument.
- BRFSS responses are self-reported.
- The deployed Streamlit app uses a sample for performance.
- Filtered subgroups with low response counts can produce unstable comparisons.
- Differences between groups should be interpreted as descriptive patterns, not causal effects.
