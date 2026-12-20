# Project Report Notes

**Title:** Social Media Engagement Prediction and Performance Analysis Using Machine Learning  
**Team:** Zair Hussain, Shahwaiz Anjum, Shayan Amin  
**Supervisor:** Sir Ali

## 1. Objective
- Analyze social media post performance across platforms, topics, sentiments, and posting times.
- Build and evaluate regression and classification models to predict `engagement_rate` and `high_engagement` (top 25% of posts) without target leakage.
- Deploy an interactive Streamlit dashboard for exploration and live prediction.

## 2. Dataset
- **Source:** `Social_Media_Engagement_Dataset.csv`
- **Size:** 12,000 posts, 28 columns, spanning **May 2024 to April 2025**.
- **Platforms:** Facebook, Instagram, Reddit, Twitter, YouTube.
- **Target:** `engagement_rate = (likes_count + comments_count + shares_count) / impressions`.
- **Classification Target:** `high_engagement` = top 25% (75th percentile) of `engagement_rate`.

## 3. Methods
- **Train/Test Split:** 80/20 random split (`random_state=42`).
- **Feature Sets:**
  - **Set A (Pre-publication):** Platform, topic, brand, campaign, phase, language, location, emotion, sentiment, time features, text/hashtag/mention features, and user-history features.
  - **Set B (With exposure):** Set A + `log1p(impressions)`.
  - **Leakage Prevention:** `likes_count`, `comments_count`, `shares_count` are strictly excluded.
- **Models:**
  - *Regression (`log1p(engagement_rate)`):* Baseline (mean), Ridge Regression, Random Forest, Gradient Boosting.
  - *Classification (`high_engagement`):* Baseline (majority), Logistic Regression, Random Forest, Gradient Boosting.

## 4. Results (Test Set)
- **Set A (Pre-publication):**
  - Regression: Best model R² ≈ `-0.006` (Ridge), MAE ≈ `0.267`, RMSE ≈ `1.128` (no better than baseline).
  - Classification: Best ROC-AUC ≈ `0.488` (Random Forest), Accuracy ≈ `0.754`, F1 = `0.000`.
- **Set B (With impressions):**
  - Regression: Gradient Boosting achieves **R² = 0.91735**, **MAE = 0.09598**, **RMSE = 0.49012**.
  - Classification: Random Forest achieves **ROC-AUC = 0.97450**, **Accuracy = 0.91750**, **F1 = 0.83417**.

## 5. Limitations
- The dataset appears synthetic: platform, topic, sentiment, and timing show no meaningful relationship with engagement.
- Set B's high accuracy is driven by `impressions` being the denominator of `engagement_rate`, not true content understanding.
- Random 80/20 split rather than a chronological time-based split.

## 6. Future Work
- Evaluate on real-world social media data with organic reach/follower dynamics.
- Incorporate NLP embeddings for post text and image/video features.
- Use a time-based train/test split to simulate real-world deployment.
