# Fixed cohort MaxEnt sensitivity (2026-12-27)
Exploratory algorithm sensitivity; not an independent field validation or a replacement for the primary five-predictor analysis.
- Same 11 species, 4,248 acoustic sites, 432 route components, uniform and target-group backgrounds.
- Identical five predictors and LQ feature scaling. 1,000 paired route bootstrap draws; original seed 20261031.
- Direct finite-background maximum entropy model: minimize log(mean_background(exp(F beta))) - mean_presence(F beta) + ||beta||²/(2 n_presence). Fixed regularization, not optimized against acoustic results; this is not the maxnet package.
- Replayed the archived six-predictor guild scores within 2.23e-16 and all 28 original reduced-predictor coefficient/interval estimates within 1.2e-15.
- Species-weighted 2°/4° AUC (uniform): logistic 0.8277/0.8112; direct MaxEnt 0.8282/0.8105. Target-group 0.7854/0.7833 vs 0.7830/0.7811.
- Uniform geographic O:S, O:V, S:V, O:S:V estimates: logistic -0.1715, -0.0858, +0.0619, +0.0419; direct MaxEnt -0.1956, -0.0946, +0.0522, +0.0328. Both negative interactions retain nonzero intervals geographically and within routes. Positive geographic estimates retain direction, but their intervals include 0.
- Target-group geographic signs all persist; only O:S has an interval below 0, barely under direct MaxEnt.
- Standard maxnet package LQ and default feature-class comparison is separately running: https://github.com/zuizui0223/frogcs/actions/runs/52085426185.
- No raster map is generated from these scores. A continuous projection requires verified environmental rasters, not spatial interpolation of listening-site values.
