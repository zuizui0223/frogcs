# Primary macroecological SDM revision — 2026-12-28

Uniform-background geographic analysis is the sole primary specification for Figure 1 and main-text acoustic coefficients. Within-route and target-group analyses are supplemental sensitivities (SI S2) only; the choice of reporting emphasis followed the completed comparison. It replaces the earlier five-predictor penalized logistic index for this analysis only. The mechanism simulations, four-sign target and previously archived sensitivity analyses use their original inputs. The choice to restrict feature classes to LQ was made after comparing several SDM families; selection within that class uses only the held-out occurrence/background data, not calling outcomes. This is a methodological sensitivity revision, not preregistration or independent confirmation. No species SDM measures seasonal larval occupancy.

- R 4.5.0, ENMeval 2.0.6, maxnet 0.1.4. Same five predictors and thinned occurrence cells; standard spatial block (lat_lon); validation.bg=partition; no clamping; no occurrence addition to background. No pooled background across guilds.
- 11 species × RM 1–5 = 55 primary candidates, plus 55 target-group sensitivity candidates = 110 total; all five per species/background have 4 computable validation CBI, AUC and OR10 folds. Maximize mean validation CBI; ties minimum OR10 (rounded 12 decimal places), maximum AUC, fewest nonzero coefficients, smallest RM. Refit on all training data.
- Average species-specific empirical percentile of unclamped link scores relative to the same 4,000 uniform backgrounds, separately within guild. The raw model is the previous standardized rank regression, with O, S, V, all pairwise interactions and the three-way interaction. The raw_route model demeans all model terms and response within route.
- The full and full_route models additionally adjust for point open water, 3-km open water, combined 3-km survey-year herbaceous/woody wetland fractions and BIO1, BIO4, BIO12, BIO15 (standardized continuous main effects).
- Whole-route bootstrap (5,000 draws, seeds 20261031–20261035, one thousand each) recalculates ranks in each resample. Pointwise percentile intervals conditional on the fitted SDMs, no multiplicity adjustment. SV-OV = S×V minus O×V.
- `candidate_metrics.csv`, `fold_metrics.csv`, `selected.csv`, and `formal_effects.csv` contain aggregate outputs only. No site coordinates, records or restricted derived point table are deposited here.

## Reproduction

Use an authorized copy of the frozen source inputs (see SI S2 and the controlled field manifest). In this directory create `inputs/` containing the original `training_presence_environment.csv.gz`, `background.csv.gz`, `naamp_site_environment.csv.gz`, `primary_site_landscape_context.csv.gz`, and the survey-year NLCD extraction `site_wetlands.csv.gz` (keyed on site; herb_fraction, woody_fraction, minimum_coverage). Inputs are not redistributed. The older source paths refer to research/results/interaction_species_sdm_20261026 and research/results/naamp_remote_vegetation_20261026; use the authorised Annual NLCD site extraction from the earlier sensitivity analysis.

```sh
Rscript fit_LQ.R inputs blk $(seq 1 22)
OPENBLAS_NUM_THREADS=1 python analyse_LQ.py
OPENBLAS_NUM_THREADS=1 python predictions.py
python figure.py
```

Figure 1 displays the four geographic interactions and fitted conditional calling-rank curves for the uniform background only. `predictions.py` replays the archived coefficients and 5,000 route-bootstrap draws, writing `geographic_prediction_curves.csv`, `geographic_prediction_slopes.csv` and `geographic_prediction_receipt.json` (aggregate, no locations). See SI S2 for display coordinates, support and limitations. `python figure.py --poster` generates a Japanese-language panel from the same outputs. Both backgrounds' coefficients, metrics and selected models remain in the original aggregate tables and SI S2. All original simulation estimates and model assumptions are unchanged. Continuous map projections for the poster used the exact same selected uniform models and confirmed all species' site percentile predictions against the stored predictions before rendering; the maps visualize 10 arcminute cells, not pond occupancy.
