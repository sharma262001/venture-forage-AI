"""
Create the small SHAP background sample used on the deployed server.

Run ONCE on your computer, from the project root, where the raw dataset is available:
    python make_background_sample.py

It writes ml/models/real-v1-background.csv (feature columns only, 300 rows, no company names).
Commit that file to GitHub. The server then needs neither the 12 MB raw dataset nor its licence question.
"""
from pathlib import Path

from ml.preprocess import DEFAULT_DATA, feature_columns, load_config, load_data

SIZE = 300
OUT = Path("ml/models/real-v1-background.csv")

config = load_config()
frame = load_data(DEFAULT_DATA, config)
sample = frame[feature_columns(config)].sample(n=min(SIZE, len(frame)), random_state=42)
OUT.parent.mkdir(parents=True, exist_ok=True)
sample.to_csv(OUT, index=False)
print(f"Saved {len(sample)} rows x {sample.shape[1]} columns to {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
