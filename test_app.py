"""AppTest coverage for the Streamlit dashboard.

Run from the project root:
    python -m pytest tests -q
"""
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from utils.data_loader import DATASET_PATH, load_dashboard_csv, load_data
from utils.model_loader import BUNDLE_PATH, reproduction_check
from utils.preprocessing import FEATURES, FORM_FEATURES
from views.prediction import validate_inputs

ROOT = Path(__file__).resolve().parent.parent
APP_PATH = ROOT / "app.py"
PAGES = [
    "📊  Overview",
    "🌐  Platform Analytics",
    "🏷️  Content Analytics",
    "📈  Engagement Trends",
    "🔥  Heatmaps",
    "🧠  ML Model Performance",
    "🎯  Engagement Prediction",
    "🗃️  Dataset Explorer",
    "ℹ️  About Project",
]
GLOBAL_FILTERS = [
    ("f_platforms", ["Facebook"], "Platform: Facebook"),
    ("f_topics", ["Pricing"], "Topic: Pricing"),
    ("f_sentiments", ["Positive"], "Sentiment: Positive"),
    ("f_phases", ["Launch"], "Phase: Launch"),
]


def _fresh_app() -> AppTest:
    """Start a new app session and check that the landing page loaded."""
    at = AppTest.from_file(str(APP_PATH), default_timeout=300)
    at.run()
    assert not at.exception
    assert not at.error
    return at


def _page_text(at: AppTest) -> str:
    return "\n".join(markdown.value for markdown in at.markdown)


def _check_clean(at: AppTest) -> None:
    assert not at.exception, [str(exc.value) for exc in at.exception]
    assert not at.error, [str(err.value) for err in at.error]


def test_all_nine_pages_render_without_errors():
    at = _fresh_app()
    assert at.radio(key="nav").options == PAGES

    for page in PAGES:
        at.radio(key="nav").set_value(page).run()
        _check_clean(at)
        assert any(markdown.value for markdown in at.markdown)


@pytest.mark.parametrize(("widget_key", "values", "chip"), GLOBAL_FILTERS)
def test_one_global_filter_updates_the_header(widget_key, values, chip):
    at = _fresh_app()
    at.multiselect(key=widget_key).set_value(values).run()
    _check_clean(at)
    assert chip in _page_text(at)


def test_date_filter_updates_the_header():
    at = _fresh_app()
    at.date_input(key="f_dates").set_value((date(2024, 6, 1), date(2024, 7, 31))).run()
    _check_clean(at)
    assert "01 Jun 2024 → 31 Jul 2024" in _page_text(at)


def test_empty_filter_shows_empty_state_and_reset_restores_it():
    at = _fresh_app()
    at.multiselect(key="f_platforms").set_value([]).run()
    _check_clean(at)
    assert "No data to display" in _page_text(at)

    reset = next(button for button in at.button if "Reset filters" in button.label)
    reset.click().run()
    _check_clean(at)
    assert "No data to display" not in _page_text(at)
    assert "All data · no filters" in _page_text(at)
    assert len(at.multiselect(key="f_platforms").value) > 0


def test_page_local_platform_filter_stays_valid_after_a_global_filter_change():
    at = _fresh_app()
    at.radio(key="nav").set_value("🌐  Platform Analytics").run()
    local = next(m for m in at.multiselect if m.key.startswith("pa_sel::"))
    assert local.value == local.options

    at.multiselect(key="f_platforms").set_value(["Twitter"]).run()
    _check_clean(at)
    local = next(m for m in at.multiselect if m.key.startswith("pa_sel::"))
    assert local.options == ["Twitter"]
    assert local.value == ["Twitter"]
    assert not any("Select at least one platform" in info.value for info in at.info)


def test_prediction_form_returns_a_real_result_and_a_24_hour_what_if():
    at = _fresh_app()
    at.radio(key="nav").set_value("🎯  Engagement Prediction").run()

    at.selectbox(key="pred_platform").set_value("Instagram")
    at.selectbox(key="pred_topic").set_value("Product")
    at.selectbox(key="pred_day").set_value("Friday")
    at.slider(key="pred_hour").set_value(18)
    at.selectbox(key="pred_sentiment").set_value("Positive")
    at.selectbox(key="pred_emotion").set_value("Happy")
    at.selectbox(key="pred_phase").set_value("Post-Launch")
    at.number_input(key="pred_impressions").set_value(75_000)
    at.slider(key="pred_hashtags").set_value(3)
    at.checkbox(key="pred_mention").check()

    predict = next(button for button in at.button if button.label == "Predict Engagement")
    predict.click().run()
    _check_clean(at)

    assert "pred_result" in at.session_state
    result, inputs, warnings = at.session_state["pred_result"]
    assert inputs["hour"] == 18
    assert inputs["impressions"] == 75_000
    assert warnings == []
    for key in ("A", "B"):
        assert np.isfinite(result[key]["rate"])
        assert 0.0 <= result[key]["prob"] <= 1.0
    assert "What-if" in _page_text(at)

    what_if = at.dataframe[0].value
    assert len(what_if) == 24
    assert list(what_if["Hour"]) == list(range(24))
    assert len(at.get("plotly_chart")) == 1


def test_dataset_explorer_search_and_download_button():
    at = _fresh_app()
    at.radio(key="nav").set_value("🗃️  Dataset Explorer").run()
    at.text_input(key="de_q").set_value("Nike").run()
    _check_clean(at)

    downloads = at.get("download_button")
    assert len(downloads) == 1
    assert downloads[0].proto.url.startswith("/mock/media/")

    at.text_input(key="de_q").set_value("no_record_matches_this_string").run()
    _check_clean(at)
    assert any("No records match" in info.value for info in at.info)


def test_validation_reports_bad_inputs_and_impression_extrapolation():
    data = load_data()
    base = {
        "platform": "Facebook", "topic_category": "Delivery", "day_of_week": "Monday",
        "hour": 12, "sentiment_label": "Negative", "emotion_type": "Angry",
        "campaign_phase": "Pre-Launch", "impressions": 50_000, "n_hashtags": 2,
        "has_mention": False,
    }
    assert validate_inputs(base, data) == ([], [])

    errors, _ = validate_inputs({**base, "hour": 24}, data)
    assert any("hour" in message.lower() for message in errors)
    errors, _ = validate_inputs({**base, "n_hashtags": 0}, data)
    assert any("hashtags" in message.lower() for message in errors)
    errors, _ = validate_inputs({**base, "platform": "LinkedIn"}, data)
    assert any("platform" in message.lower() for message in errors)
    _, warnings = validate_inputs({**base, "impressions": 500_000}, data)
    assert any("outside the range" in message.lower() for message in warnings)


def test_saved_bundle_reproduces_all_exported_test_metrics():
    bundle = joblib.load(BUNDLE_PATH)
    reg = load_dashboard_csv("model_results_regression.csv")
    clf = load_dashboard_csv("model_results_classification.csv")
    difference = reproduction_check(bundle, reg, clf)
    assert difference is not None
    assert difference < 1e-5


def test_interaction_counts_are_never_model_inputs():
    forbidden = {"likes_count", "comments_count", "shares_count", "engagement_rate", "high_engagement"}
    for features in list(FEATURES.values()) + list(FORM_FEATURES.values()):
        assert not forbidden.intersection(features)
