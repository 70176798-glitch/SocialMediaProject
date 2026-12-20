"""Train and save the models from the command line:  python train_models.py

The dashboard only loads this saved file. Run this script again if the bundle is
missing, the dataset changes, or scikit-learn is upgraded."""
import pandas as pd
import joblib

from utils.data_loader import DATASET_PATH, MODEL_DIR
from utils.model_loader import BUNDLE_PATH, train_bundle
from utils.preprocessing import engineer_features


def main():
    data = engineer_features(pd.read_csv(DATASET_PATH, parse_dates=["timestamp"]))
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(train_bundle(data), BUNDLE_PATH, compress=3)
    print("Saved", BUNDLE_PATH)


if __name__ == "__main__":
    main()
