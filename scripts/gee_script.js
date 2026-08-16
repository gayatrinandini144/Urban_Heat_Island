/**
 * P2: Urban Heat Island Analysis
 * Google Earth Engine Script
 *
 * HOW TO USE:
 * 1. Go to https://code.earthengine.google.com/
 * 2. Paste this entire script into the code editor
 * 3. Update the AOI coordinates below for your city
 * 4. Click RUN
 * 5. Check Console tab for statistics and histogram
 * 6. Go to Tasks tab -> Run exports to save GeoTIFFs to Google Drive
 */

// =============================================================================
// 1. Define Area of Interest
// =============================================================================
// OPTION A: Rectangle — update [west, south, east, north]
var aoi = ee.Geometry.Rectangle([78.20, 17.20, 78.70, 17.60]); // Hyderabad

// OPTION B: Draw on map using the Geometry tools, then replace:
// var aoi = geometry;

Map.centerObject(aoi, 11);
Map.addLayer(
  ee.Image().paint(aoi, 0, 2),
  {palette: ['black']},
  'AOI Boundary'
);

// =============================================================================
// 2. Load Landsat-8 Collection 2 Level 2
// =============================================================================
var l8 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
  .filterBounds(aoi)
  .filterDate('2023-01-01', '2023-04-30')  // Change as needed
  .filter(ee.Filter.lt('CLOUD_COVER', 10))
  .median()
  .clip(aoi);

print('Available bands:', l8.bandNames());

// =============================================================================
// 3. Scale optical bands (Collection 2 scale factors)
// =============================================================================
var optical = l8.select(['SR_B4', 'SR_B5'])
  .multiply(0.0000275)
  .add(-0.2);

// =============================================================================
// 4. NDVI
// =============================================================================
var ndvi = optical.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI');

Map.addLayer(
  ndvi,
  {min: -0.2, max: 0.6, palette: ['brown', 'white', 'green']},
  'NDVI'
);

// =============================================================================
// 5. Land Surface Temperature (LST in Celsius)
// =============================================================================
// ST_B10 = Surface Temperature band
// Scale: 0.00341802, Offset: 149.0 (USGS Collection 2 L2)
var lst = l8.select('ST_B10')
  .multiply(0.00341802)
  .add(149.0)
  .subtract(273.15)  // Kelvin to Celsius
  .rename('LST');

Map.addLayer(
  lst,
  {min: 20, max: 45, palette: ['blue', 'cyan', 'yellow', 'orange', 'red']},
  'LST (Celsius)'
);

// =============================================================================
// 6. UHI Zones (LST >= 35 degrees C)
// =============================================================================
var uhi = lst.gt(35).rename('UHI');

Map.addLayer(
  uhi.updateMask(uhi),
  {palette: ['red']},
  'UHI Zones (>35 C)'
);

// =============================================================================
// 7. Built-up Mask (low NDVI = built-up / bare)
// =============================================================================
var builtup = ndvi.lt(0.2).rename('BuiltUp');

Map.addLayer(
  builtup.updateMask(builtup),
  {palette: ['#555555']},
  'Built-up Areas'
);

// =============================================================================
// 8. LST Classification (4 classes)
// =============================================================================
var lst_class = ee.Image(0)
  .where(lst.lt(28), 1)
  .where(lst.gte(28).and(lst.lt(35)), 2)
  .where(lst.gte(35).and(lst.lt(40)), 3)
  .where(lst.gte(40), 4)
  .clip(aoi)
  .rename('LST_Class');

Map.addLayer(
  lst_class,
  {min: 1, max: 4, palette: ['#2166ac', '#f4a582', '#d6604d', '#b2182b']},
  'LST Classification'
);

// =============================================================================
// 9. Statistics
// =============================================================================
var lst_stats = lst.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.min(),    '', true)
    .combine(ee.Reducer.max(),    '', true)
    .combine(ee.Reducer.stdDev(), '', true),
  geometry:  aoi,
  scale:     30,
  maxPixels: 1e13
});
print('LST Statistics (Celsius):', lst_stats);

var uhi_area = uhi.multiply(ee.Image.pixelArea())
  .reduceRegion({
    reducer:   ee.Reducer.sum(),
    geometry:  aoi,
    scale:     30,
    maxPixels: 1e13
  });
print('UHI Area (sq.m):', uhi_area);

var ndvi_stats = ndvi.reduceRegion({
  reducer:   ee.Reducer.mean(),
  geometry:  aoi,
  scale:     30,
  maxPixels: 1e13
});
print('Mean NDVI:', ndvi_stats);

// =============================================================================
// 10. LST Histogram Chart
// =============================================================================
var hist = ui.Chart.image.histogram({
  image:      lst,
  region:     aoi,
  scale:      30,
  maxPixels:  1e13,
  maxBuckets: 30
}).setOptions({
  title:  'LST Distribution',
  hAxis:  {title: 'LST (Celsius)'},
  vAxis:  {title: 'Pixel Count'},
  colors: ['#d73027']
});
print(hist);

// =============================================================================
// 11. Exports (go to Tasks tab to run)
// =============================================================================
Export.image.toDrive({
  image:           lst,
  description:     'LST_Map_P2',
  folder:          'GEE_UHI_Project',
  fileNamePrefix:  'LST',
  scale:           30,
  region:          aoi,
  fileFormat:      'GeoTIFF',
  maxPixels:       1e13
});

Export.image.toDrive({
  image:           uhi,
  description:     'UHI_Zones_P2',
  folder:          'GEE_UHI_Project',
  fileNamePrefix:  'UHI_Zones',
  scale:           30,
  region:          aoi,
  fileFormat:      'GeoTIFF',
  maxPixels:       1e13
});

Export.image.toDrive({
  image:           lst_class,
  description:     'LST_Classified_P2',
  folder:          'GEE_UHI_Project',
  fileNamePrefix:  'LST_Classified',
  scale:           30,
  region:          aoi,
  fileFormat:      'GeoTIFF',
  maxPixels:       1e13
});

Export.image.toDrive({
  image:           ndvi,
  description:     'NDVI_P2',
  folder:          'GEE_UHI_Project',
  fileNamePrefix:  'NDVI',
  scale:           30,
  region:          aoi,
  fileFormat:      'GeoTIFF',
  maxPixels:       1e13
});

print('Script loaded successfully!');
print('Check map layers and Console for stats.');
print('Go to Tasks tab -> Run to export files to Google Drive.');
