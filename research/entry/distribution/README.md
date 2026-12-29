# Vegetation effects and staggered entry

## Evidence

The frozen AECO list contains 408 species. See coverage408.csv and ages.csv. Of 213 distinct search keys (including secondary accounts and related versions), Europe PMC returned 160 metadata records, 153 abstracts and 48 full text bodies. See screened.csv and the zero-based key in ../additions.csv. The automated flag is a triage aid with false positives. [Review of the 22 remaining hits](review22.csv) supersedes review_needed in the original screen. We found no further verified laying-to-entry pair in these flagged contexts. We combined the [BioC and abstract check](https://github.com/zuizui0223/frogcs/actions/runs/52555758110) with manual article and web checks. Some sources were available only in part. A rejected time token does not rule out other timings elsewhere in the study. Unretrieved sources may contain additional data.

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

## Joint sensitivity to species and food webs

[Actions replay](https://github.com/zuizui0223/frogcs/actions/runs/52555830854) and local results agreed byte for byte. Place effects.csv.gz from the grid run in the repository root and run `OPENBLAS_NUM_THREADS=1 python research/entry/uncertainty.py`. The script checks every portfolio mean against the previous integration. It draws 256 webs with replacement per replicate and resamples species independently within each portfolio, retaining all series of each selected species. Each stage uses paired webs within a replicate for baseline and shifted dates and across portfolios. Seed 194, 5,000 replicates, pointwise percentile intervals. Neither publication clustering nor phylogeny, calendar uncertainty or selective coverage is corrected. Singleton groups have no species variation.

[Uncertainty](uncertainty.csv) shows 0 of 152 rows with baseline and shifted 95% intervals strictly on opposite sides of zero. Rows overlap and are not independent tests. At offset 10, the six species with nonfoam burrow proxies shift EL by −0.1059 [−0.1446, −0.0701] and LL by +0.1615 [+0.1189, +0.2069]. Final intervals include zero. Direction frequency is the fraction of draws with baseline in its original direction and final mean in the opposite direction. It is not a field probability. The 46-day shared-pond stress test answers a separate question.

[Contrasts](contrasts.csv) compare the proxy schedules of those six species with eight branch-foam entry schedules in the same webs. Long-duration early predators yield lower vegetation effects under the burrow schedules at offsets 0 and 10. Long-duration late predators yield higher effects at both offsets. Short-duration early predators give different directions at the two offsets. The underlying data types and taxa differ between groups. The model changes arrival timing only and cannot identify a causal effect of nest construction.

## Does predator timing change the difference between schedules?

[Interaction](interaction.csv) uses the same sampled species and webs across all calendars (5,000 draws, seed 408). Run `python research/entry/interaction.py` with the inputs described above. [Actions replay](https://github.com/zuizui0223/frogcs/actions/runs/52556267693) matched uncertainty.csv and contrasts.csv byte for byte. The maximum absolute difference in interaction.csv was 5.56 × 10⁻¹⁷ or less from floating point rounding. For each predator duration we subtract the early schedule contrast from the late schedule contrast. Positive estimates mean that later predator emergence shifts the vegetation effect upward for the six burrow proxy schedules relative to the eight branch-foam schedules. The pointwise intervals are conditional on these selected species and model assumptions.

With 60-day predators the interaction is +0.273 [0.194, 0.350] at offset 0 and +0.247 [0.181, 0.316] at offset 10. All 5,000 draws at either offset give negative early and positive late contrasts. With 40-day predators the interaction falls from +0.171 to +0.041 between offsets. At offset 10 both contrasts are positive. This is a change in the relative ranking of two modeled schedules. It does not establish a reversal of the vegetation effect itself in either population.
