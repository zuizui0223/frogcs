// Run in an authorized Google Earth Engine Code Editor project.
// Catalog: https://gee-community-catalog.org/projects/gcl/
// The community catalog does not certify the full-version source variant;
// the exports are candidates only until the original-point audit passes.
var prefix = 'projects/sat-io/open-datasets/global_consensus_landcover/';
var region = ee.Geometry.Rectangle([-125.2, 23.8, -65.8, 50.2], null, false);
var step = 1 / 120;
function exportLayer(asset, name) {
  var im = ee.Image(prefix + asset).select(0);
  var p = im.projection().getInfo();
  print(name, p, im.bandNames());
  var t = p.transform;
  var aligned = function(x) { return Math.abs(x-Math.round(x)) < 1e-6; };
  if (p.crs !== 'EPSG:4326' ||
      Math.abs(t[0]-step)>1e-10 || Math.abs(t[4]+step)>1e-10 ||
      Math.abs(t[1])>1e-12 || Math.abs(t[3])>1e-12 ||
      !aligned((t[2]+180)/step) || !aligned((90-t[5])/step)) {
    throw new Error('Native EarthEnv grid mismatch: ' + name);
  }
  // Export at the asset's unmodified native resolution and alignment.
  // Preserve values and masked pixels; do not aggregate or interpolate.
  Export.image.toDrive({
    image: im.unmask(255).toUint8(),
    description: name, folder: 'frogcs_earthenv', fileNamePrefix: name,
    region: region, crs: p.crs, crsTransform: t, maxPixels: 1e9,
    fileFormat: 'GeoTIFF', formatOptions: {noData: 255, cloudOptimized: true}
  });
}
exportLayer('regularly_flooded_vegetation', 'earthenv_gee_flooded_candidate');
exportLayer('open_water', 'earthenv_gee_water_candidate');
