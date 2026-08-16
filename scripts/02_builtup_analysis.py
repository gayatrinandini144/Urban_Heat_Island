"""
Script 02: Built-up Density Analysis
Project P2: Urban Heat Island Analysis

Derives a built-up mask from Landsat-8 bands using:
  - Low NDVI proxy (< 0.2 = likely built-up / bare)
  - Kernel density to show spatial concentration
"""

import numpy as np
import rasterio
from rasterio.mask import mask
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.ndimage import uniform_filter
import os

B4_PATH  = "data/raw/LC08_B4.TIF"
B5_PATH  = "data/raw/LC08_B5.TIF"
AOI_PATH = "data/raw/AOI.shp"

NDVI_BUILTUP_THRESHOLD = 0.2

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


def main():
    print("=" * 55)
    print("  P2 - Built-up Density Analysis")
    print("=" * 55)

    aoi  = gpd.read_file(AOI_PATH).to_crs("EPSG:32644")
    geom = [aoi.geometry.union_all().__geo_interface__]

    print("\n[1] Reading bands...")
    b4, profile = read_clipped(B4_PATH, geom)
    b5, _       = read_clipped(B5_PATH, geom)

    print("[2] Calculating NDVI...")
    ndvi = (b5 - b4) / (b5 + b4 + 1e-10)
    ndvi = np.clip(ndvi, -1, 1)

    print("[3] Generating built-up mask (NDVI < 0.2)...")
    builtup_mask = (ndvi < NDVI_BUILTUP_THRESHOLD).astype(np.uint8)

    profile.update(dtype=rasterio.uint8, count=1, nodata=255)
    with rasterio.open("data/processed/builtup_mask.tif", "w", **profile) as dst:
        dst.write(builtup_mask, 1)
    print("  Saved -> data/processed/builtup_mask.tif")

    print("[4] Calculating built-up density...")
    density = uniform_filter(builtup_mask.astype(np.float32), size=15)
    profile.update(dtype=rasterio.float32)
    with rasterio.open("data/processed/builtup_density.tif", "w", **profile) as dst:
        dst.write(density, 1)
    print("  Saved -> data/processed/builtup_density.tif")

    total_pixels   = builtup_mask.size
    builtup_pixels = int(np.sum(builtup_mask == 1))
    pixel_area_sqkm = (30 * 30) / 1_000_000
    builtup_area   = builtup_pixels * pixel_area_sqkm

    print("\n" + "=" * 55)
    print("  Built-up Analysis Complete!")
    print(f"  Built-up pixels : {builtup_pixels:,}")
    print(f"  Built-up area   : {builtup_area:.2f} sq.km")
    print(f"  Built-up %      : {100*builtup_pixels/total_pixels:.1f}%")
    print("=" * 55)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Built-up Density Analysis — P2", fontsize=14, fontweight='bold')
    axes[0].imshow(ndvi, cmap='RdYlGn', vmin=-0.2, vmax=0.6)
    axes[0].set_title("NDVI", fontweight='bold')
    axes[0].axis('off')
    cmap_b = mcolors.ListedColormap(['white', 'gray'])
    axes[1].imshow(builtup_mask, cmap=cmap_b, vmin=0, vmax=1)
    axes[1].set_title("Built-up Mask (NDVI < 0.2)", fontweight='bold')
    axes[1].axis('off')
    plt.tight_layout()
    plt.savefig("data/output/builtup_map.png", dpi=150, bbox_inches='tight')
    print("  Map saved -> data/output/builtup_map.png")
    plt.show()


if __name__ == "__main__":
    main()
