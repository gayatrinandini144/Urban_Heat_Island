# P2: Urban Heat Island Analysis
## Land Surface Temperature & Built-up Density

### Project Structure
```
P2_Urban_Heat_Island/
├── data/
│   ├── raw/          ← Place your Landsat-8 bands here (B4, B5, B10, MTL.txt, AOI.shp)
│   ├── processed/    ← Intermediate outputs (auto-generated)
│   └── output/       ← Final maps and statistics (auto-generated)
├── scripts/
│   ├── 01_lst_calculation.py
│   ├── 02_builtup_analysis.py
│   ├── 03_uhi_mapping.py
│   ├── 04_area_stats.py
│   └── gee_script.js
├── maps/             ← Save your final cartographic outputs here
├── requirements.txt
└── README.md
```

### Data Download
1. **Landsat-8**: https://earthexplorer.usgs.gov/
   - Collection 2, Level 2, OLI/TIRS
   - Download B4.TIF, B5.TIF, B10.TIF, MTL.txt
2. **AOI Shapefile**: https://gadm.org/ (India → Level 2 District)

### Setup & Run (Python)
```bash
pip install -r requirements.txt

python scripts/01_lst_calculation.py   # DN → Radiance → BT → NDVI → Emissivity → LST
python scripts/02_builtup_analysis.py  # Built-up density mask
python scripts/03_uhi_mapping.py       # UHI classification + map
python scripts/04_area_stats.py        # Area statistics CSV
```

### Google Earth Engine
- Open scripts/gee_script.js
- Paste into https://code.earthengine.google.com/
- Adjust AOI coordinates for your city
- Click Run, then export via Tasks tab

### Key Metadata (from MTL.txt)
| Variable | MTL.txt Field              |
|----------|----------------------------|
| ML       | RADIANCE_MULT_BAND_10      |
| AL       | RADIANCE_ADD_BAND_10       |
| K1       | K1_CONSTANT_BAND_10        |
| K2       | K2_CONSTANT_BAND_10        |

### Outputs
| File                    | Description                        |
|-------------------------|------------------------------------|
| lst.tif                 | Land Surface Temperature (°C)      |
| lst_classified.tif      | 4-class heat zone raster           |
| uhi_zones.tif           | Binary UHI hotspot mask            |
| uhi_map.png             | Visualization map                  |
| area_statistics.csv     | Area (km²) per temperature class   |

### Temperature Classification
| Class | Range       | Category              |
|-------|-------------|-----------------------|
| 1     | < 28°C      | Low Temperature       |
| 2     | 28–35°C     | Moderate Temperature  |
| 3     | 35–40°C     | High Temperature (UHI)|
| 4     | > 40°C      | Extreme UHI Zone      |

### Tips
- Use Jan–Mar imagery for Hyderabad (minimal cloud, peak dry season)
- Cloud cover < 10% recommended
- UTM Zone 44N (EPSG:32644) for Hyderabad area
