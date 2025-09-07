# scripts/extract_features.py
from pathlib import Path
import pandas as pd
import numpy as np
from astropy.timeseries import BoxLeastSquares
from tqdm import tqdm

IN_DIR  = Path("data/processed/lightcurves_clean")
FEAT_DIR = Path("data/processed/features")
FEAT_DIR.mkdir(parents=True, exist_ok=True)
OUT_CSV = FEAT_DIR / "lightcurve_features.csv"

rows = []
files = list(IN_DIR.glob("*.csv"))

for csv_path in tqdm(files, desc="BLS feature extraction"):
    df = pd.read_csv(csv_path)
    # Guard: need enough points
    if len(df) < 500 or df["flux"].std() == 0 or df["time"].isna().any():
        continue

    t = df["time"].values
    y = df["flux"].values
    y = (y - np.median(y))  # center

    # Period search grid (tuned for short-period transits; adjust as needed)
    min_period, max_period = 0.5, 30.0     # days
    durations = np.linspace(0.03, 0.3, 10) # days
    periods = np.linspace(min_period, max_period, 5000)

    bls = BoxLeastSquares(t, y)
    res = bls.power(periods, durations)
    i = np.argmax(res.power)

    best_period   = res.period[i]
    best_duration = res.duration[i]
    best_depth    = res.depth[i]
    snr           = res.power[i] / (np.std(res.power) + 1e-9)

    rows.append({
        "file": csv_path.name,
        "period_days": float(best_period),
        "duration_days": float(best_duration),
        "depth": float(best_depth),
        "snr": float(snr),
        "n_points": int(len(df))
    })

pd.DataFrame(rows).to_csv(OUT_CSV, index=False)
print(f"Saved features → {OUT_CSV}")
