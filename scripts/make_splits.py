# scripts/make_splits.py
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

FEAT = Path("data/processed/features/lightcurve_features.csv")
SPLIT_DIR = Path("data/processed/splits")
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(FEAT)

# If you have labels, merge them here (example):
# labels = pd.read_csv("data/raw/kaggle_labels.csv")  # file, label
# df = df.merge(labels, on="file", how="left")

# No labels? Just split features for downstream unsupervised/inspection:
train_df, temp = train_test_split(df, test_size=0.3, random_state=42)
val_df, test_df = train_test_split(temp, test_size=0.5, random_state=42)

train_df.to_csv(SPLIT_DIR / "train.csv", index=False)
val_df.to_csv(SPLIT_DIR / "val.csv", index=False)
test_df.to_csv(SPLIT_DIR / "test.csv", index=False)
print("Wrote train/val/test CSVs to data/processed/splits/")
