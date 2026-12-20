import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components import charts
from components.metric_cards import callout, section
from components.theme import PRIMARY, SECONDARY
from utils.data_loader import DAYS, PHASE_ORDER
from utils.model_loader import get_bundle, predict_one

CATEGORY_COLUMNS = {
    "platform": "platform",
    "topic_category": "topic category",
    "day_of_week": "day of week",
    "sentiment_label": "sentiment",
    "emotion_type": "emotion type",
    "campaign_phase": "campaign phase",
}


def _card(label, big, sub, badge=None):
    b = f'<div style="margin-top:.5rem">{badge}</div>' if badge else ""
    return f'<div class="result-card"><div class="lbl">{label}</div><div class="big">{big}</div><div style="color:var(--muted);font-size:.88rem">{sub}</div>{b}</div>'


def validate_inputs(inputs: dict, df: pd.DataFrame):
    """Return (errors, warnings) for one prediction form submission.

    Errors stop the prediction; warnings flag values outside the training range
    but still allow the model to return a result.
    """
    errors, warnings = [], []
    if inputs.get("impressions") is None:
        errors.append("Expected impressions is required. Enter a whole number of at least 1.")
    else:
        impressions = inputs["impressions"]
        if not np.isfinite(float(impressions)) or float(impressions) < 1:
            errors.append("Expected impressions must be at least 1.")
        elif float(impressions) > 10_000_000:
            errors.append("Expected impressions must be 10,000,000 or less.")
        elif not (df.impressions.min() <= impressions <= df.impressions.max()):
            warnings.append(
                f"Expected impressions ({int(impressions):,}) are outside the range in the training data "
                f"({int(df.impressions.min()):,}–{int(df.impressions.max()):,}). The model cannot extrapolate, "
                "so treat this result with extra caution.")

    hour = inputs.get("hour")
    if hour is None or not isinstance(hour, (int, np.integer)) or not 0 <= int(hour) <= 23:
        errors.append("Posting hour must be a whole number between 0 and 23.")

    n_hashtags = inputs.get("n_hashtags")
    low, high = int(df.n_hashtags.min()), int(df.n_hashtags.max())
    if n_hashtags is None or not isinstance(n_hashtags, (int, np.integer)) or not low <= int(n_hashtags) <= high:
        errors.append(f"Number of hashtags must be a whole number between {low} and {high} for this dataset.")

    for column, label in CATEGORY_COLUMNS.items():
        if inputs.get(column) not in set(df[column].unique()):
            errors.append(f"Please choose a valid {label}.")
    return errors, warnings


def _what_if_rows(bundle, df, base_inputs):
    """Ask the saved models for every posting hour, holding all other inputs fixed."""
    rows = []
    for hour in range(24):
        result = predict_one(bundle, df, {**base_inputs, "hour": hour})
        rows.append({
            "hour": hour,
            "rate_with_impressions": result["B"]["rate"],
            "probability_with_impressions": result["B"]["prob"],
            "rate_without_impressions": result["A"]["rate"],
        })
    return pd.DataFrame(rows)


def _what_if_section(bundle, df, base_inputs):
    section("What-if: the same post at different posting hours",
            "Every value below is a real call to the saved models with only the posting hour changed — nothing else.")
    rows = _what_if_rows(bundle, df, base_inputs)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=rows.hour, y=rows.rate_with_impressions, mode="lines+markers", name="Predicted rate",
        line=dict(color=PRIMARY, width=2.6), marker=dict(size=5),
        hovertemplate="Hour %{x}:00<br>Predicted rate %{y:.4f}<extra></extra>"))
    chosen = rows[rows.hour == base_inputs["hour"]]
    fig.add_trace(go.Scatter(
        x=chosen.hour, y=chosen.rate_with_impressions, mode="markers", name=f"Chosen hour ({base_inputs['hour']:02d}:00)",
        marker=dict(color=SECONDARY, size=14, line=dict(color="#F8FAFC", width=2)),
        hovertemplate="Chosen hour %{x}:00<br>Predicted rate %{y:.4f}<extra></extra>"))
    fig.add_vline(x=base_inputs["hour"], line=dict(color=SECONDARY, dash="dash", width=1))
    fig.update_layout(title="Predicted engagement rate by posting hour",
                      xaxis_title="Posting hour", yaxis_title="Predicted engagement rate")
    fig.update_xaxes(dtick=2, range=[-0.5, 23.5])
    charts.show(fig, 330, key="pred_whatif")

    spread = rows.rate_with_impressions.max() - rows.rate_with_impressions.min()
    st.caption(f"Across all 24 hours the predicted rate ranges from {rows.rate_with_impressions.min():.3f} to "
               f"{rows.rate_with_impressions.max():.3f} (a difference of {spread:.3f}). This is a what-if comparison "
               "of model outputs, not evidence that posting hour causes a change in engagement.")
    with st.expander("Show the 24-hour comparison table"):
        table = rows.rename(columns={
            "hour": "Hour",
            "rate_with_impressions": "Rate with impressions",
            "probability_with_impressions": "High-engagement probability",
            "rate_without_impressions": "Rate without impressions",
        })
        table["High-engagement probability (%)"] = table.pop("High-engagement probability") * 100
        st.dataframe(
            table, hide_index=True, width="stretch",
            column_config={
                "Hour": st.column_config.NumberColumn(format="%d"),
                "Rate with impressions": st.column_config.NumberColumn(format="%.4f"),
                "High-engagement probability (%)": st.column_config.NumberColumn(format="%.1f"),
                "Rate without impressions": st.column_config.NumberColumn(format="%.4f"),
            })


def render(f, df, flt):
    bundle = get_bundle(df, len(df))
    median = float(df.engagement_rate.median())
    cut = bundle["high_cut"]
    imp_min, imp_max = int(df.impressions.min()), int(df.impressions.max())
    hash_min, hash_max = int(df.n_hashtags.min()), int(df.n_hashtags.max())

    section("Predict Your Social Media Engagement", "Fill in the post details and press the button. Predictions come from the saved Gradient Boosting models trained on this dataset.")
    with st.form("predict_form"):
        c1, c2, c3 = st.columns(3)
        platform = c1.selectbox("Platform", sorted(df.platform.unique()), key="pred_platform")
        topic = c1.selectbox("Topic category", sorted(df.topic_category.unique()), key="pred_topic")
        day = c1.selectbox("Day of week", DAYS, key="pred_day")
        hour = c2.slider("Posting hour (0–23)", 0, 23, 12, key="pred_hour")
        sentiment = c2.selectbox("Sentiment", sorted(df.sentiment_label.unique()), key="pred_sentiment")
        emotion = c2.selectbox("Emotion type", sorted(df.emotion_type.unique()), key="pred_emotion")
        phase = c3.selectbox("Campaign phase", [p for p in PHASE_ORDER if p in set(df.campaign_phase)],
                             key="pred_phase")
        impressions = c3.number_input("Expected impressions", min_value=1, max_value=10_000_000,
                                      value=int(df.impressions.median()), step=1000, key="pred_impressions",
                                      help=f"Impressions in the dataset range from {imp_min:,} to {imp_max:,}.")
        hashtags = c3.slider("Number of hashtags", hash_min, hash_max, max(hash_min, min(2, hash_max)),
                             key="pred_hashtags", help=f"Posts in the dataset have {hash_min}–{hash_max} hashtags.")
        mention = c3.checkbox("Contains a mention (@)", key="pred_mention")
        go = st.form_submit_button("Predict Engagement", type="primary", width="stretch")

    if go:
        inputs = dict(platform=platform, topic_category=topic, day_of_week=day, hour=hour,
                      sentiment_label=sentiment, emotion_type=emotion, campaign_phase=phase,
                      impressions=impressions, n_hashtags=hashtags, has_mention=mention)
        errors, warnings = validate_inputs(inputs, df)
        if errors:
            st.session_state.pop("pred_result", None)
            for message in errors:
                st.error(message)
            return
        try:
            st.session_state["pred_result"] = (predict_one(bundle, df, inputs), inputs, warnings)
        except Exception as e:
            st.session_state.pop("pred_result", None)
            st.error(f"Prediction failed: {type(e).__name__}: {e}")
            return

    if "pred_result" not in st.session_state:
        st.info("No prediction yet — choose the inputs above and click **Predict Engagement**.")
        return

    res, inp, warnings = st.session_state["pred_result"]
    rate, prob = res["B"]["rate"], res["B"]["prob"]
    high = prob >= 0.5
    for warning in warnings:
        st.warning(warning)

    section("Results", f"Using impressions = {inp['impressions']:,} · {inp['platform']} · {inp['topic_category']} · {inp['day_of_week']} {inp['hour']:02d}:00")
    a, b = st.columns(2)
    ratio = rate / median
    with a:
        st.markdown(_card("Predicted engagement rate", f"{rate:.3f}", f"≈ {rate:.1%} of impressions · dataset median {median:.3f} "
                          f"({'+' if rate >= median else '−'}{abs(rate / median - 1):.0%} vs median)"), unsafe_allow_html=True)
    with b:
        badge = '<span class="badge hi">● High engagement likely</span>' if high else '<span class="badge lo">● Low / typical engagement</span>'
        st.markdown(_card("High engagement probability", f"{prob:.0%}", f"chance of being in the top 25% (rate ≥ {cut:.3f}) · baseline chance = 25%", badge),
                    unsafe_allow_html=True)

    section("Interpretation")
    where = "above" if rate >= median else "below"
    callout(f"The model predicts an engagement rate of <b>{rate:.3f}</b>, which is <b>{ratio:.1f}×</b> the dataset median ({median:.3f}) — {where} the typical post. "
            f"The probability of reaching the top-25% category (rate ≥ {cut:.3f}) is <b>{prob:.0%}</b>, so the post is classified as "
            f"<b>{'high' if high else 'low / typical'}</b> engagement.", "ok" if high else "")

    _what_if_section(bundle, df, inp)

    section("Pre-publication check (no impressions)", "The same post, but without telling the model how many impressions it will get.")
    a, b = st.columns(2)
    with a:
        st.markdown(_card("Predicted rate · without impressions", f"{res['A']['rate']:.3f}", f"vs dataset median {median:.3f}"), unsafe_allow_html=True)
    with b:
        st.markdown(_card("High-engagement probability · without impressions", f"{res['A']['prob']:.0%}", "baseline chance = 25%"), unsafe_allow_html=True)
    st.write("")
    callout(f"<b>Model limitations.</b> Without impressions the models have essentially no skill (held-out R² = {bundle['predictor']['A']['test_r2']:.3f}, "
            f"ROC-AUC = {bundle['predictor']['A']['test_auc']:.3f}), so the pre-publication numbers above are close to the dataset average whatever you choose. "
            f"With impressions the models score R² = {bundle['predictor']['B']['test_r2']:.3f} and ROC-AUC = {bundle['predictor']['B']['test_auc']:.3f}, "
            "but only because engagement rate = interactions ÷ impressions — a higher impressions value mechanically lowers the rate. "
            "Platform, topic, timing, sentiment and emotion add almost no predictive value in this dataset. "
            "Do not read the results as proof that these content choices drive engagement.", "warn")
    with st.expander("How this prediction was made"):
        st.markdown(f"""
- The form inputs are put through the same preprocessing as training: one-hot encoding of categories (`handle_unknown='ignore'`, `min_frequency=20`), standard scaling of numbers, and `log1p(impressions)`.
- Two Gradient Boosting models (regression on `log1p(engagement rate)`, classification of the top-25% label) were trained once on {bundle['n_train']:,} posts and saved to `models/model_bundle.joblib`.
- The regression output is converted back to a normal rate with `expm1`.
- Held-out test scores on {bundle['n_test']:,} posts: without impressions R² {bundle['predictor']['A']['test_r2']:.3f} / AUC {bundle['predictor']['A']['test_auc']:.3f};
  with impressions R² {bundle['predictor']['B']['test_r2']:.3f} / AUC {bundle['predictor']['B']['test_auc']:.3f}.
- These use the 10 form inputs, a smaller feature set than the notebook's (which also has brand, campaign, language, location, user history, etc.), so scores differ slightly from the Model Performance page.
- The what-if chart makes 24 separate predictions from the same saved models; it changes only the posting hour.
""")
