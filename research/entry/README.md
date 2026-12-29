# How much delay can change the modeled vegetation effect?

Exploratory extension of frogcs S8. Independent of the submission manuscript. No changes to the main model, observational analyses or AECO pool.

![Simulated vegetation effects by delay](timing.svg)

## Result

In the fixed P1 scenario with water through day 180, a long (60 day) salamander season starting on day 0 gives a positive average effect of vegetation at baseline. It first turns negative after a 28 day frog delay. When the salamander season starts on day 40 the baseline is negative and the average first turns positive after 34 days. Pointwise food-web bootstrap intervals first exclude zero on the opposite side at 29 and 40 days, respectively. The boundaries depend on rates, calendar and the half-day size and overlap calculations. They are not estimates of universal biological thresholds. Under short salamander duration the early baseline interval spans zero and the late scenario does not reverse.

## Observations and transfer

[Pool](pool.csv) retains species and exact portfolios from AECO Actions 52116941835, artifact 17979555197, species_axes.csv. Archive SHA256 61f9b212d1840d0009019d13ebf054597f54481b3c108073888440caf09bec8b. Preserve labels even if current taxonomy or observed natural history differ. A portfolio describes the species and need not identify which site type produced a measurement.

[Source ledger](times.csv) separates reported larval drops, emergence from foam, dated captive records, experimental transfers, immersion and hatching proxies. No imputation of missing durations. Single ages constrain location only. Unknown laying dates, retention limits and isolated egg hatching times are excluded from paired ranges. Nine nest-bound species have no analogous external larval entry. Other unreviewed species could also lack that stage. This is not a comparative test of differences between architectures.

* In the Western Ghats the three directly observed drop ranges span two to four days. Neither long-duration mean changes sign when the earliest drop is assigned to day 20. This is consistent with some individual webs changing sign.
* The 21.1 day difference between experimental transfer means for Leptodactylus fuscus is evaluated to the last whole day inside the range. A shift from offsets 0 to 21 retains both signs, while 20 to 41 changes both. Anchors are illustrative, not inferred breeding dates.
* The primary Garvoc account in Anstis 2010 p.415 distinguishes first hatching on day 26 or 27 from the last on day 72 in three partially submerged G. laevis clutches. The 47 days in the later comparison table should not be used as the last age. In this experiment hatching releases larvae in water. Natural field entry and successful recruitment are unmeasured. The 45 and 46 day extremes yield similar results. In G. victoriana the first clutch spans days 27–53.
* The Pseudophryne australis hatching envelope includes delays with both signs but the late end lies beyond both regular predator windows. Do not infer a sustained reversal from an interior crossing.

## Timing sensitivity

Each model run moves a whole cohort. We keep oviposition fixed hypothetically, map the earliest reported age to day 20 plus an anchor of 0, 10, 20 or 30 days, and examine grid points within the width. We do not assume every day in a range was observed. No slope or date distribution can be inferred from two endpoints. Calendar offsets and absolute ages are different variables.

For a 46 day shift from baseline, EL goes from +0.1163 to −0.0233 and LL from −0.1860 to +0.0699. Respectively 183 and 125 of the same 256 webs switch sign in either direction. A uniform average across separate offsets 0 through 46 retains baseline signs (+0.0315 and −0.0647). A weighted average of only the earliest and latest scenarios reaches zero with 83.3% and 72.7% weight on the later scenario. These are weights on independent scenarios, not fractions of tadpoles in one pond. Neither calculation simulates simultaneous staggered arrivals. Rates, larval period, vegetation structure and predator calendars are not fitted to these taxa.

## Replay

Run `python research/scripts/entry_grid.py` and `python research/entry/join.py entry_output` in the [grid environment](../../.github/workflows/entry_grid.yml). The original kernel checks all 32,768 baseline vertices against the archive, then uses the paired 11 and 00 arms on 256 webs under four salamander calendars and eight supply corners. Outcome is the difference in mean log frog cohort abundance over the final 20 of 80 simulated years. The grid covers days 0–60 at one-day spacing and 65–130 every five days. The pointwise intervals resample webs 2,000 times and do not cover observation error, multiple comparisons or model uncertainty.

[Grid run](https://github.com/zuizui0223/frogcs/actions/runs/52547442363) · [Matched replay](https://github.com/zuizui0223/frogcs/actions/runs/52549038559) · [Delay grid](grid.csv) · [Species and anchors](envelopes.csv) · [Calendar weighting](calendar_weights.csv). For a later replay after artifact expiry use the two commands above, or update the workflow run ID to a fresh grid run.

## Literature search and checks

[Search run](https://github.com/zuizui0223/frogcs/actions/runs/52547699632) returned 51/51 Europe PMC batches and 56/56 Crossref genus queries. There were 4,443 returned records before duplicate removal, 252 index/species hits for 93 species and 213 distinct bibliographic keys. The 48 keys with number–time tokens can refer to unrelated measurements. [Index](index.csv) retains keys per species. The top 100 or 60 results per query, exact binomina and sparse abstracts constrain coverage. Separate targeted full-text searches supplied records too. Indexed candidates are not all reviewed and do not define the denominator for extraction.

[Coverage](coverage.csv) has 408 species. Thirteen have an age or interval in the provisional ledger, including two point-only records. Of the eleven with ranges, just three have explicit oviposition-to-drop ranges in the Western Ghats study. That study includes field mating observations and captive development, so the drops are not classified as undisturbed field recruitment. Nine additional species are nest-bound, four have an excluded record and 382 remain unclassified. Do not treat unknown as zero. The [auxiliary Dryad query](https://github.com/zuizui0223/frogcs/actions/runs/52549391043) returned HTTP 403 and 401. The [paper](https://doi.org/10.1111/evo.13973) reports imposed submergence at 33 days after fertilisation for Pseudophryne guentheri. Neither that age nor post-submergence latency is a field range. No raw records used from this workbook.

Verified Actions artifact 18154878814 (SHA256 8959abe8c4fb2ff8bd86d6855a8f856007cf5b12cbef384098efd6e1e2eb1f3f). All three joined CSVs matched the local replay byte for byte. No pooled global effect, field fitness reversal, optimal schedule or paired information test follows from these results.
