# scripts/fetch_exoplanet_metadata.py
from astroquery.nasa_exoplanet_archive import NasaExoplanetArchive
import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

# Pull confirmed planets (PS table). Filter to transiting (good for light-curve work).
# Select commonly useful columns; add more if you need them.
cols = [
    "pl_name","hostname","disc_year","discoverymethod","sy_snum","sy_pnum",
    "sy_dist","st_teff","st_rad","st_mass","pl_orbper","pl_rade","pl_radj",
]
table = NasaExoplanetArchive.query_criteria(
    table="ps",
    select=",".join(cols),
    where="discoverymethod='Transit'"
)
df = table.to_pandas()
df.to_csv(RAW / "exoplanets_metadata.csv", index=False)
print(f"Saved {len(df)} rows to data/raw/exoplanets_metadata.csv")
