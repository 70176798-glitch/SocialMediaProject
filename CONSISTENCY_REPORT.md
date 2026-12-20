# Consistency Report: Notebook, Exported CSVs, Legacy App, and Current App

This report compares `SocialMediaEngagementAnalysis.ipynb`, `dashboard_data/*.csv`, `legacy/app_original.py`, and the current Streamlit application (`app.py`, `train_models.py`, `utils/preprocessing.py`, `views/`).

## 1. Summary of Findings

The current application (`train_models.py` + `models/model_bundle.joblib` + `views/model_performance.py`) **reproduces the notebook's exported test metrics** (`dashboard_data/model_results_regression.csv` and `dashboard_data/model_results_classification.csv`) to within `< 1e-5` (verified by `reproduction_check()` in `tests/test_app.py`).

## 2. Detailed Comparison

### Feature Sets
- **Notebook & Current App (`utils/preprocessing.py`):**
  - **Set A (`A: pre-publication`):** Platform, topic, brand, campaign, phase, language, location, emotion, sentiment, time features (`hour`, `day_of_week`, `month`, `is_weekend`), text/hashtag/mention features, and user-history features.
  - **Set B (`B: with exposure (impressions)`):** Set A + `log1p(impressions)`.
  - **Target leakage prevention:** `likes_count`, `comments_count`, `shares_count`, `engagement_rate`, and `high_engagement` are never used as model inputs.
- **Prediction Form (`FORM_FEATURES` in `utils/preprocessing.py`):**
  - The interactive prediction form collects 10 user-facing inputs (platform, topic, day of week, hour, sentiment, emotion, campaign phase, impressions, hashtag count, mention flag) and fills the remaining dataset columns (brand, campaign, language, location, text length, user history) with dataset defaults/medians so the trained pipeline can score a single post cleanly.
- **Legacy App (`legacy/app_original.py`):**
  - Older prototype that only included Gradient Boosting and did not expose the full Set A vs. Set B comparison or the `dashboard_data/*.csv` reproduction check.

### Train/Test Split & Thresholds
- **Split:** 80/20 random train/test split with `random_state=42` in both the notebook and `train_models.py`.
- **Classification Threshold:** `high_engagement` is defined as the top 25% (75th percentile) of `engagement_rate` in both the notebook and the app.

### Models & Hyper-parameters
- **Regression (`log1p(engagement_rate)` target):** Baseline (mean), Ridge regression, Random Forest, and Gradient Boosting.
- **Classification (`high_engagement` target):** Baseline (majority), Logistic Regression, Random Forest, and Gradient Boosting.
- All hyper-parameters in `train_models.py` match the notebook, as confirmed by `reproduction_check(bundle, reg, clf) < 1e-5`.

## 3. Recommendations
1. **Keep `train_models.py` and `utils/preprocessing.py` unchanged** — they already match the notebook and exported CSVs.
2. **Keep `legacy/app_original.py` only as historical reference** — do not use it for grading or presentation.
3. **Keep the honest ML framing** in `views/model_performance.py` and `views/prediction.py` explaining why Set A has no predictive power (`R² ≈ -0.006`, `ROC-AUC ≈ 0.49`) while Set B's high scores (`R² ≈ 0.917`, `ROC-AUC ≈ 0.975`) come from `impressions` being the denominator of `engagement_rate`.
