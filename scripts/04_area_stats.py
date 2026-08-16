"""
Script 04: Area Statistics and Final Report
Project P2: Urban Heat Island Analysis

Calculates area of each temperature class in sq.km and
generates a summary CSV + bar chart.
"""

import numpy as np
import rasterio
import pandas as pd
import matplotlib.pyplot as plt
import os

LST_PATH      = "data/processed/lst_classified.tif"
BUILTUP_PATH  = "data/processed/builtup_mask.tif"
LST_RAW_PATH  = "data/processed/lst.tif"

LABELS = {
    1: "Low (<28 C)",
    2: "Moderate (28-35 C)",
    3: "High (35-40 C)",
    4: "Extreme (>40 C)"
}
COLORS = ['#2166ac', '#f4a582', '#d6604d', '#b2182b']

os.makedirs("data/output", exist_ok=True)


def main():
    print("=" * 55)
    print("  P2 - Area Statistics & Report")
    print("=" * 55)

    with rasterio.open(LST_PATH) as src:
        classified = src.read(1)
        res = src.res

    with rasterio.open(BUILTUP_PATH) as src:
        builtup = src.read(1)

    with rasterio.open(LST_RAW_PATH) as src:
        lst = src.read(1)

    pixel_area_sqkm = (res[0] * res[1]) / 1_000_000

    rows = []
    for cls, label in LABELS.items():
        mask_cls       = (classified == cls)
        count          = int(np.sum(mask_cls))
        area           = count * pixel_area_sqkm
        builtup_in_cls = int(np.sum(mask_cls & (builtup == 1)))
        builtup_pct    = (builtup_in_cls / count * 100) if count > 0 else 0
        mean_lst       = float(np.nanmean(lst[mask_cls])) if count > 0 else 0

        rows.append({
            "Class":           cls,
            "Category":        label,
            "Pixel Count":     count,
            "Area (sq.km)":    round(area, 4),
            "Built-up Pixels": builtup_in_cls,
            "Built-up %":      round(builtup_pct, 2),
            "Mean LST (C)":    round(mean_lst, 2)
        })

    df = pd.DataFrame(rows)
    df.to_csv("data/output/area_statistics.csv", index=False)

    print("\nArea Statistics:")
    print(df.to_string(index=False))

    total_area = df["Area (sq.km)"].sum()
    uhi_area   = df[df["Class"].isin([3, 4])]["Area (sq.km)"].sum()
    print(f"\n  Total study area : {total_area:.2f} sq.km")
    print(f"  UHI zone area    : {uhi_area:.2f} sq.km ({100*uhi_area/total_area:.1f}%)")
    print("\n  Saved -> data/output/area_statistics.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("UHI Zone Statistics — P2", fontsize=14, fontweight='bold')

    axes[0].bar(df["Category"], df["Area (sq.km)"], color=COLORS)
    axes[0].set_xlabel("Temperature Category")
    axes[0].set_ylabel("Area (sq.km)")
    axes[0].set_title("Area by Temperature Class")
    axes[0].tick_params(axis='x', rotation=15)
    for bar, val in zip(axes[0].patches, df["Area (sq.km)"]):
        axes[0].text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() + 0.5,
                     f"{val:.1f}", ha='center', va='bottom', fontsize=9)

    axes[1].bar(df["Category"], df["Built-up %"], color=COLORS)
    axes[1].set_xlabel("Temperature Category")
    axes[1].set_ylabel("Built-up Area (%)")
    axes[1].set_title("Built-up % in Each Temperature Class")
    axes[1].tick_params(axis='x', rotation=15)

    plt.tight_layout()
    plt.savefig("data/output/area_statistics_chart.png", dpi=150, bbox_inches='tight')
    print("  Chart saved -> data/output/area_statistics_chart.png")
    plt.show()

    print("\n" + "=" * 55)
    print("  All Statistics Complete!")
    print("=" * 55)


if __name__ == "__main__":
    main()
