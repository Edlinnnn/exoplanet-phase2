# scripts/convert_and_clean.py
from pathlib import Path
import pandas as pd
import numpy as np
import lightkurve as lk
from tqdm import tqdm

RAW_DIRS = [Path("data/raw/kepler"), Path("data/raw/tess")]
OUT_DIR  = Path("data/processed/lightcurves_clean")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def process_one(path: Path) -> Path | None:
    try:
        # LightKurve reads FITS and returns LightCurve object
        lc = lk.read(str(path))

        # Basic cleaning: drop NaNs, normalize flux, remove trends
        lc = lc.remove_nans().normalize()
        lc = lc.flatten(window_length=401)  # detrend

        df = pd.DataFrame({
            "time": lc.time.value,                    # days
            "flux": lc.flux.value,                    # normalized
            "flux_err": getattr(lc, "flux_err", np.nan),
            "quality": getattr(lc, "quality", np.nan),
            "mission": lc.mission,
            "targetid": lc.targetid
        })

        out_name = path.stem + ".csv"
        out_path = OUT_DIR / out_name
        df.to_csv(out_path, index=False)
        return out_path
    except Exception:
        return None

all_fits = []
for d in RAW_DIRS:
    if d.exists():
        all_fits.extend(list(d.glob("**/*.fits")))

saved = 0
for p in tqdm(all_fits, desc="FITS→CSV"):
    if process_one(p):
        saved += 1

print(f"Saved {saved} cleaned CSVs to {OUT_DIR}")
