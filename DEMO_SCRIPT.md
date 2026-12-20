# 5-Minute Demo Script (Presentation to Sir Ali)

**Team:** Zair Hussain, Shahwaiz Anjum, Shayan Amin  
**Course:** Machine Learning | **Supervisor:** Sir Ali

---

## Walkthrough Order (5 Minutes)

1. **📊 Overview** (~30s)  
   *"This is our interactive ML dashboard built on 12,000 social media posts from May 2024 to April 2025 across 5 platforms, showing overall engagement rate, impressions, and key KPIs."*

2. **🌐 Platform Analytics** (~30s)  
   *"Here we compare Facebook, Instagram, Reddit, Twitter, and YouTube side-by-side—notice how average engagement rates are nearly identical across platforms, which is our first clue that the dataset is synthetic."*

3. **🏷️ Content Analytics** (~30s)  
   *"This page breaks down engagement by topic, sentiment, emotion, brand, and campaign phase, showing that content attributes alone do not separate high-engagement posts from normal ones."*

4. **📈 Engagement Trends** (~30s)  
   *"We track monthly, daily, and hourly engagement trends over the 12-month window to check for seasonality or optimal posting times."*

5. **🔥 Heatmaps** (~20s)  
   *"The heatmaps cross-tabulate platform × topic and day × hour to confirm there are no hidden interaction hotspots."*

6. **🧠 ML Model Performance** (~1m 15s)  
   *"Here we compare 4 regression and 4 classification models across two feature sets: without impressions (Set A, R² ≈ -0.006, ROC-AUC ≈ 0.49) versus with impressions (Set B, R² ≈ 0.917, ROC-AUC ≈ 0.975), proving that pre-publication features have no signal and Set B's high score comes from impressions being the denominator of engagement rate."*

7. **🎯 Engagement Prediction** (~45s)  
   *"In the live predictor, you can test a post's platform, topic, timing, and impressions—we show both Set A and Set B predictions plus a 24-hour what-if chart."*

8. **🗃️ Dataset Explorer** (~20s)  
   *"You can search any keyword like 'Nike' (1,219 rows), filter the raw dataset, and export the filtered slice as CSV."*

9. **ℹ️ About Project** (~20s)  
   *"Finally, the About page documents our team, methodology, and dataset details."*

---

## 3 Likely Questions & Answers

1. **Q: Why is the model useless without impressions (R² ≈ -0.006, ROC-AUC ≈ 0.49)?**  
   **A:** Because in this dataset, pre-publication features (platform, topic, sentiment, posting hour) are statistically independent of engagement. Without `impressions`, no model can beat the dataset mean.

2. **Q: Why does adding impressions jump R² to 0.917 and ROC-AUC to 0.975?**  
   **A:** Because `engagement_rate = (likes + comments + shares) / impressions`. Since `impressions` is the denominator of the target variable, including it gives the model strong arithmetic signal—not because it learned what makes content engaging.

3. **Q: Did you include likes, comments, or shares as model inputs?**  
   **A:** Never. Including them would be direct target leakage since their sum divided by impressions is the exact target. All models exclude interaction counts.
