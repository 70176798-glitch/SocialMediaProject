"""Social Media Engagement Dashboard - entry point.

Run:   streamlit run app.py      (opens http://localhost:8501)

app.py only wires things together:  sidebar (navigation + global filters)  ->  one page module in views/.
"""
import streamlit as st

st.set_page_config(page_title="Engagement IQ · Social Media Analytics", page_icon="📊", layout="wide",
                   initial_sidebar_state="auto")

from components import navbar, sidebar, theme                      # noqa: E402
from components.metric_cards import empty_state                    # noqa: E402
from utils.data_loader import DataMissingError, load_data          # noqa: E402
from utils.model_loader import ModelBundleError                    # noqa: E402
from utils.preprocessing import apply_filters                      # noqa: E402
from views import (about, content_analytics, dataset_explorer, engagement_trends, heatmaps,  # noqa: E402
                   model_performance, overview, platform_analytics, prediction)

# page name -> (module, title, subtitle, uses_global_filters)
ROUTES = {
    "Overview": (overview, "Social Media Analytics", "Welcome back — here is how your social content is performing.", True),
    "Platform Analytics": (platform_analytics, "Platform Analytics", "Compare engagement across platforms.", True),
    "Content Analytics": (content_analytics, "Content Analytics", "Which topics, brands, campaigns and moods engage best?", True),
    "Engagement Trends": (engagement_trends, "Engagement Trends", "How engagement changes over time.", True),
    "Heatmaps": (heatmaps, "Heatmaps", "Median engagement rate across two dimensions at once.", True),
    "ML Model Performance": (model_performance, "ML Model Performance", "Regression and classification results from the project notebook.", False),
    "Engagement Prediction": (prediction, "Engagement Prediction", "Try the trained models on a post of your own.", False),
    "Dataset Explorer": (dataset_explorer, "Dataset Explorer", "Search, filter and download the raw posts.", False),
    "About Project": (about, "About Project", "Social Media Engagement Prediction and Performance Analysis Using Machine Learning", False),
}

try:
    df = load_data()
except DataMissingError as e:
    st.error(f"**Dataset file is missing.** {e}\n\nPut `Social_Media_Engagement_Dataset.csv` in the same folder as `app.py`.")
    st.stop()
except Exception as e:  # unreadable / malformed file
    st.error(f"**Could not read the dataset.** {type(e).__name__}: {e}")
    st.stop()

page, flt, defaults = sidebar.render(df)
theme.inject_css()

module, title, subtitle, uses_filters = ROUTES[page]
f = apply_filters(df, flt)
navbar.header(title, subtitle, df, f, flt, defaults, show_filters=uses_filters)

if uses_filters and f.empty:
    empty_state()
    st.stop()

try:
    module.render(f if uses_filters else df, df, flt)
except ModelBundleError as e:
    st.error(f"**Saved models are not ready.** {e}")
except Exception as e:  # never fail silently - show the reason on the page
    st.error(f"**Something went wrong while rendering “{page}”.** {type(e).__name__}: {e}")
    st.exception(e)
