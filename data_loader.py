"""Data loading. Paths use pathlib so they work on Windows, macOS and Linux.
The original CSV is only ever read, never written."""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "Social_Media_Engagement_Dataset.csv"
DASH_DIR = ROOT / "dashboard_data"
MODEL_DIR = ROOT / "models"

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PHASE_ORDER = ["Pre-Launch", "Launch", "Post-Launch"]


class DataMissingError(Exception):
    pass


@st.cache_data(show_spinner="Loading dataset...")
def load_data() -> pd.DataFrame:
    from utils.preprocessing import engineer_features

    if not DATASET_PATH.exists():
        raise DataMissingError(f"Dataset not found: {DATASET_PATH}")
    raw = pd.read_csv(DATASET_PATH, parse_dates=["timestamp"])
    return engineer_features(raw)


@st.cache_data(show_spinner=False)
def load_dashboard_csv(name: str):
    """Read one of the CSV files exported by the notebook. Returns None if missing."""
    path = DASH_DIR / name
    if not path.exists():
        return None
    return pd.read_csv(path)
