# Social Media Engagement Prediction & Performance Analysis

**Team:** Zair Hussain, Shahwaiz Anjum, Shayan Amin  
**Course:** Machine Learning | **Supervisor:** Sir Ali

An interactive Streamlit ML dashboard analyzing 12,000 social media posts (May 2024 – Apr 2025) across Facebook, Instagram, Reddit, Twitter, and YouTube.

## Windows Setup & Run

```powershell
cd "C:\Users\Administrator\Desktop\ML project\SocialMediaProject"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## Retraining Models

Models are pre-saved in `models/model_bundle.joblib` and cached by Streamlit (never retrained on button clicks). To retrain from scratch:

```powershell
.\venv\Scripts\python.exe train_models.py
```

## Running Automated Tests

```powershell
.\venv\Scripts\python.exe -m pytest tests -q
```

## Folder Map

- `app.py` — Main Streamlit router and global sidebar filters
- `views/` — 9 dashboard pages (`overview`, `platform_analytics`, `content_analytics`, `engagement_trends`, `heatmaps`, `model_performance`, `prediction`, `dataset_explorer`, `about`)
- `components/` — Shared UI theme, sidebar, navbar, metric cards, and Plotly charts
- `utils/` — Data loader, preprocessing pipeline, and model loader (`reproduction_check`)
- `models/` — Saved `model_bundle.joblib`
- `dashboard_data/` — Exported CSVs from `SocialMediaEngagementAnalysis.ipynb`
- `tests/` — `AppTest` suite (`tests/test_app.py`)
- `DEMO_SCRIPT.md` — 5-minute presentation walkthrough for Sir Ali
- `PROJECT_REPORT_NOTES.md` — Summary notes for the final report
- `CONSISTENCY_REPORT.md` — Comparison of notebook, CSVs, legacy app, and current app
