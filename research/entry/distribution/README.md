# Vegetation effects and staggered entry

## Evidence

The frozen AECO list contains 408 species. See coverage408.csv and ages.csv. Of 213 distinct search keys (including secondary accounts and related versions), Europe PMC returned 160 metadata records, 153 abstracts and 48 full text bodies. See screened.csv and the zero-based key in ../additions.csv. The automated flag is a triage aid with false positives. 22 flagged keys lack a final assessment. Unretrieved sources may contain additional data.

The main set combines 5 previous records, 3 additional species from the search and 5 via related literature. These include captive observations and foam exits. Time origins include mating and fertilization. Landing in open water is not always documented. Another 11 species contribute only to sensitivity tests. One conflicting nest label is excluded, 9 species are nest-bound and 374 are unresolved. Missing ages remain missing.

## Between species

portfolio.csv averages independent single-arrival simulations across species with the same exact AECO label. Core excludes related literature. Entry includes it. Expanded adds proxies. Each species gets equal weight, divided equally among its series. Early, middle, uniform and late use the endpoints, midpoint or 200 equal bins of each interval. These distributions are assumptions. Age 2.625 days maps to model day 20 plus 0, 10 or 20 days. Earlier ages are clamped there. We interpolate mean effects on ../grid.csv and omit unsupported ranges.

Under uniform weights no entry group reverses the long-duration salamander contrasts relative to its anchor. Early short-duration predators give a nominal reversal in four groups at offset zero, but the starting effect is +0.0021 with a web interval spanning zero. For six nonfoam burrow species with proxies at offset 10, EL changes from +0.0928 to −0.0131 and LL from −0.1435 to +0.0180. Both survive all single-species omissions. LL stays negative using earliest endpoints. Neither reverses at offset zero.

## Within a pond

The P1 model splits the same input across cohorts sharing predators. Vegetation effect measures the 11 minus 00 contrast in log frog abundance over the last 20 of 80 years. Salamanders start on day 0 or 40 and develop for 60 or 40 days (E/L and L/S respectively). Odonates start on day 20 with alternatives 10 and 40. Frog development is fixed at 45 days with water through day 180. These calendars are scenarios, without local predator calibration.

The 26–72 day partial immersion observations for Geocrinia laevis motivate a 46-day stress test. The three equally weighted pulses on days 20, 43 and 66 share the same mean as synchronous day 43. Under EL and day 20 odonates the paired change is −0.0850 (pointwise 95% interval −0.1160 to −0.0553 from 2,000 web resamples). Five equal pulses give a negative mean but positive median. Only 14 of 256 webs switch from positive to negative and 6 switch back in the opposite direction. Moving odonates makes at least one endpoint interval include zero. No field frequency or population-wide reversal can be inferred.

## Verification

See [screen](https://github.com/zuizui0223/frogcs/actions/runs/52551021680), [pulses](https://github.com/zuizui0223/frogcs/actions/runs/52550857471), [matched means](https://github.com/zuizui0223/frogcs/actions/runs/52551341417), [shapes](https://github.com/zuizui0223/frogcs/actions/runs/52552008228) and [integration](https://github.com/zuizui0223/frogcs/actions/runs/52552983231). checks.csv reports numerical agreement with single cohorts. Replay from repository root with the simulation workflow dependencies after artifact expiry.

```bash
mkdir -p inputs
cut -d, -f1-7 research/entry/distribution/screened.csv > inputs/screen.csv
python research/scripts/entry_pulses.py
python research/scripts/entry_matched.py
python research/scripts/entry_shape.py
cp shape_output/paired.csv.gz pulse_output/matched.csv inputs/
python research/entry/portfolio.py
```
