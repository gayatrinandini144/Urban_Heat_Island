"""
Script 01: Land Surface Temperature (LST) Calculation
Project P2: Urban Heat Island Analysis

Steps:
  1. DN → TOA Radiance (Band 10)
  2. Radiance → Brightness Temperature (Kelvin)
  3. Calculate NDVI (Band 4, Band 5)
  4. Estimate Land Surface Emissivity (LSE)
  5. Calculate LST (Celsius)
"""

import numpy as np
import rasterio
from rasterio.mask import mask
import geopandas as gpd
import os

# ─── CONFIG — Update paths and constants from your MTL.txt ───────────────────
B4_PATH  = "data/raw/LC08_B4.TIF"
B5_PATH  = "data/raw/LC08_B5.TIF"
B10_PATH = "data/raw/LC08_B10.TIF"
AOI_PATH = "data/raw/AOI.shp"

# From MTL.txt (Landsat-8 Collection 2 L2 defaults shown)
ML = 3.342e-4   # RADIANCE_MULT_BAND_10
AL = 0.1        # RADIANCE_ADD_BAND_10
K1 = 774.8853   # K1_CONSTANT_BAND_10
K2 = 1321.0789  # K2_CONSTANT_BAND_10

NDVI_MIN   = 0.2
NDVI_MAX   = 0.5
WAVELENGTH = 10.895e-6  # meters (Band 10 central wavelength)
RHO        = 1.438e-2   # h*c/sigma (m.K)

os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/output", exist_ok=True)


def read_clipped(path, geom):
    with rasterio.open(path) as src:
        out_img, out_transform = mask(src, geom, crop=True)
        profile = src.profile.copy()
        profile.update({
            "height": out_img.shape[1],
            "width":  out_img.shape[2],
            "transform": out_transform
        })
    return out_img[0].astype(np.float32), profile


def save_raster(array, profile, path):
    profile.update(dtype=rasterio.float32, count=1, nodata=np.nan)
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(array.astype(np.float32), 1)
    print(f"  Saved -> {path}")


def main():
    print("=" * 55)
    print("  P2 - LST Calculation Pipeline")
    print("=" * 55)

    print("\n[0] Loading AOI shapefile...")
    aoi  = gpd.read_file(AOI_PATH).to_crs("EPSG:32644")
    geom = [aoi.geometry.union_all().__geo_interface__]

    print("\n[1] Reading and clipping Landsat-8 bands...")
    b4,  profile = read_clipped(B4_PATH,  geom)
    b5,  _       = read_clipped(B5_PATH,  geom)
    b10, _       = read_clipped(B10_PATH, geom)
    print(f"    Band shape: {b4.shape}")

    print("\n[2] DN -> TOA Radiance...")
    radiance = ML * b10 + AL
    radiance = np.where(b10 > 0, radiance, np.nan)
    save_raster(radiance, profile, "data/processed/radiance_B10.tif")

    print("\n[3] Radiance -> Brightness Temperature (K)...")
    BT = K2 / np.log((K1 / radiance) + 1)
    save_raster(BT, profile, "data/processed/brightness_temp.tif")
    print(f"    BT range: {np.nanmin(BT):.2f}K - {np.nanmax(BT):.2f}K")

    print("\n[4] Calculating NDVI...")
    ndvi = (b5 - b4) / (b5 + b4 + 1e-10)
    ndvi = np.clip(ndvi, -1, 1)
    save_raster(ndvi, profile, "data/processed/ndvi.tif")

    print("\n[5] Estimating Land Surface Emissivity...")
    Pv = ((ndvi - NDVI_MIN) / (NDVI_MAX - NDVI_MIN)) ** 2
    Pv = np.clip(Pv, 0, 1)
    emissivity = 0.004 * Pv + 0.986
    save_raster(emissivity, profile, "data/processed/emissivity.tif")

    print("\n[6] Calculating LST (Celsius)...")
    lst = BT / (1 + (WAVELENGTH * BT / RHO) * np.log(emissivity))
    lst_celsius = lst - 273.15
    save_raster(lst_celsius, profile, "data/processed/lst.tif")

    print("\n" + "=" * 55)
    print("  LST Calculation Complete!")
    print(f"  Min LST : {np.nanmin(lst_celsius):.2f} C")
    print(f"  Max LST : {np.nanmax(lst_celsius):.2f} C")
    print(f"  Mean LST: {np.nanmean(lst_celsius):.2f} C")
    print("=" * 55)


if __name__ == "__main__":
    main()
