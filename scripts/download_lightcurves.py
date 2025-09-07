# scripts/download_lightcurves.py
from pathlib import Path
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import lightkurve as lk

RAW_KEPLER = Path("data/raw/kepler")
RAW_TESS   = Path("data/raw/tess")
for p in (RAW_KEPLER, RAW_TESS):
    p.mkdir(parents=True, exist_ok=True)

# Use the host star or planet name to find light curves
meta = pd.read_csv("data/raw/exoplanets_metadata.csv")

# Keep a small subset on first run (edit/remove head() once you’re happy)
targets = meta["hostname"].dropna().drop_duplicates().head(50)

def safe_download(target):
    """Download both Kepler and TESS lightcurves for one target."""
    k_count, t_count = 0, 0
    try:
        srch_kep = lk.search_lightcurve(target=target, mission="Kepler")
        if srch_kep and len(srch_kep) > 0:
            paths = srch_kep.download_all(download_dir=str(RAW_KEPLER))
            if paths is not None:
                k_count += len(paths)
    except Exception as e:
        return f"[FAIL] {target} (Kepler failed: {e})"

    try:
        srch_tess = lk.search_lightcurve(target=target, mission="TESS")
        if srch_tess and len(srch_tess) > 0:
            paths = srch_tess.download_all(download_dir=str(RAW_TESS))
            if paths is not None:
                t_count += len(paths)
    except Exception as e:
        return f"[FAIL] {target} (TESS failed: {e})"

    return f"[OK] {target} (Kepler: {k_count}, TESS: {t_count})"

def main():
    results = []
    # Increase workers for more parallelism (5–10 is safe)
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(safe_download, t): t for t in targets}
        for future in as_completed(futures):
            results.append(future.result())
            print(results[-1])

    print("\nAll downloads complete.")
    for r in results:
        print(r)

if __name__ == "__main__":
    main()
