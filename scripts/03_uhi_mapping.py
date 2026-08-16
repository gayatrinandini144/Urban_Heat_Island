"""
Script 03: UHI Classification and Mapping
Project P2: Urban Heat Island Analysis

Classifies LST into heat zones and overlays with built-up density.
Adjust temperature thresholds based on your city and season.
"""

import numpy as np
import rasterio
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patches as mpatches
import os

LST_PATH     = "data/processed/lst.tif"
BUILTUP_PATH = "data/processed/builtup_mask.tif"

UHI_THRESHOLD = 35  # degrees C

os.makedirs("data/output", exist_ok=True)


def main():
    print("=" * 55)
    print("  P2 - UHI Classification & Mapping")
    print("=" * 55)

    with rasterio.open(LST_PATH) as src:
        lst     = src.read(1)
        profile = src.profile.copy()

    with rasterio.open(BUILTUP_PATH) as src:
        builtup = src.read(1)

    print(f"\n[1] LST range: {np.nanmin(lst):.2f}C - {np.nanmax(lst):.2f}C")

    print("[2] Classifying LST into heat zones...")
    classified = np.zeros_like(lst, dtype=np.uint8)
    classified[(lst < 28)]               = 1
    classified[(lst >= 28) & (lst < 35)] = 2
    classified[(lst >= 35) & (lst < 40)] = 3
    classified[lst >= 40]                = 4

    profile.update(dtype=rasterio.uint8, count=1, nodata=0)
    with rasterio.open("data/processed/lst_classified.tif", "w", **profile) as dst:
        dst.write(classified, 1)
    print("  Saved -> data/processed/lst_classified.tif")

    uhi = (lst >= UHI_THRESHOLD).astype(np.uint8)
    with rasterio.open("data/output/uhi_zones.tif", "w", **profile) as dst:
        dst.write(uhi, 1)
    print("  Saved -> data/output/uhi_zones.tif")

    print("\n[3] Generating 4-panel map...")
    COLORS = ['#2166ac', '#92c5de', '#f4a582', '#d6604d', '#b2182b']

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle("Urban Heat Island Analysis — P2", fontsize=16, fontweight='bold')

    im1 = axes[0,0].imshow(lst, cmap='RdYlBu_r', vmin=20, vmax=45)
    plt.colorbar(im1, ax=axes[0,0], label="LST (C)", fraction=0.046)
    axes[0,0].set_title("Land Surface Temperature (C)", fontweight='bold')
    axes[0,0].axis('off')

    cmap_cls = mcolors.ListedColormap(COLORS)
    axes[0,1].imshow(classified, cmap=cmap_cls, vmin=0, vmax=4)
    legend_patches = [
        mpatches.Patch(color=COLORS[1], label='Low (<28 C)'),
        mpatches.Patch(color=COLORS[2], label='Moderate (28-35 C)'),
        mpatches.Patch(color=COLORS[3], label='High (35-40 C)'),
        mpatches.Patch(color=COLORS[4], label='Extreme (>40 C)'),
    ]
    axes[0,1].legend(handles=legend_patches, loc='lower left', fontsize=8)
    axes[0,1].set_title("LST Classification", fontweight='bold')
    axes[0,1].axis('off')

    axes[1,0].imshow(lst, cmap='gray', vmin=20, vmax=45)
    uhi_display = np.ma.masked_where(uhi == 0, uhi)
    axes[1,0].imshow(uhi_display, cmap='Reds', alpha=0.7, vmin=0, vmax=1)
    axes[1,0].set_title(f"UHI Zones (LST >= {UHI_THRESHOLD} C)", fontweight='bold')
    axes[1,0].axis('off')

    axes[1,1].imshow(builtup, cmap='Greys', alpha=0.5)
    axes[1,1].imshow(uhi_display, cmap='hot', alpha=0.6, vmin=0, vmax=1)
    p1 = mpatches.Patch(color='gray', label='Built-up Area')
    p2 = mpatches.Patch(color='red',  label='UHI Zone')
    axes[1,1].legend(handles=[p1, p2], loc='lower left', fontsize=8)
    axes[1,1].set_title("Built-up vs UHI Overlay", fontweight='bold')
    axes[1,1].axis('off')

    plt.tight_layout()
    plt.savefig("data/output/uhi_map.png", dpi=200, bbox_inches='tight')
    print("  Map saved -> data/output/uhi_map.png")
    plt.show()

    print("\n" + "=" * 55)
    print("  UHI Mapping Complete!")
    print("=" * 55)


if __name__ == "__main__":
    main()
