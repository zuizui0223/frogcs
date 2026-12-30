# Developmental timing and habitat function: primary-source evidence audit

30 December 2026. This record supports the current manuscript and its Supplementary Methods S5. No original frogcs simulations, geographic coefficients, SDM fits, or sample definitions were changed. Literature documents distinct ecological processes; it does not calibrate the composite model.

## PAYOFF evidence checked against original publications

- [PAYOFF Macro75–76, PR #514](https://github.com/zuizui0223/payoff/pull/514), branch `analysis/payoff-b-macro76-frog-cue-20261228`. Macro75 Fig. 5 digitization and Macro76 Fig. 6 digitization are transparent summaries of publication figures. They are not reconstructed raw samples.
- Willink, B., Palmer, M. S., Landberg, T., Vonesh, J. R., & Warkentin, K. M. (2014), [Environmental context shapes immediate and cumulative costs of risk-induced early hatching](https://doi.org/10.1007/s10682-013-9661-z), Evolutionary Ecology 28:103–116. [Author-hosted full text](https://beatrizwillink.com/papers/Willink_et_al_EE_2014.pdf), pp. 110–112, Figs. 4–5. At equal 24 h exposure, early minus late mortality: aeshnids −16.3 pp (CI −21.9 to −10.8); belostomatids +7.1 pp (3.3–11.0); libellulids no detected effect. At age seven days, early hatching increased cumulative mortality by 9.0, 23.5 and 53.5 pp for libellulids, aeshnids and belostomatids respectively, with earlier water entry (72 vs 24 h aquatic exposure) and safe eggs before water entry. These contrasts come from separate experiments, so do not subtract them to isolate a causal duration effect. The study establishes predator- and endpoint-dependent mortality; no vegetation or caudate manipulation.
- Warkentin, K. M. (2000), [Wasp predation and wasp-induced hatching of red-eyed treefrog eggs](https://doi.org/10.1006/anbe.2000.1508), Animal Behaviour 60:503–510. [Institutional PDF](https://repository.si.edu/handle/10088/1306), pp. 507–508. Of directly attacked embryos, 15/17 that hatched escaped; 24/26 non-hatching embryos were killed, two remained injured and counted alive in the test. Hatch/escape is a conditional observation, not randomized or long-term survivorship.
- Warkentin, K. M. (2005), [How do embryos assess risk? Vibrational cues in predator-induced hatching of red-eyed treefrogs](https://doi.org/10.1016/j.anbehav.2004.09.019), Animal Behaviour 70:59–71. [Institutional PDF](https://repository.si.edu/handle/10088/3987), Fig. 6, pp. 66–68. Two snake-vs-matched-rain contrasts (10 clutches per stimulus category for each contrast) yielded Mann–Whitney U=0 and U=1. Approximate PAYOFF digitized hatching fractions at 10 min are 24.6%/0.84%; these are behavioral responses, not an independent test of sensory accuracy.

PAYOFF Macro75 extracted Fig. 5 survival proportions E/L of .835/.925 (libellulids), .300/.535 (aeshnids), .395/.930 (belostomatids). The published cumulative mortality differences are reproduced by L−E. Macro76 combines these with digitized playback values to explore assumed egg-risk/response scenarios. Its positive/negative cue gains, mixture weights, and egg mortality accounting bounds are conditional calculations, not measured field outcomes; they are not adopted as frogcs findings or used to calibrate any model rate or calendar. The model addresses aquatic overlap after entry, not optimal egg-stage hatching behavior.

## Other verified references

- Michel & Adams (2009), [Differential effects of structural complexity on predator foraging behavior](https://doi.org/10.1093/beheco/arp005), Behavioral Ecology 20:313–317. Publisher abstract reports *Anax junius* reduced activity and slightly fewer captures under simulated vegetation, and *Dytiscus* altered its foraging mode with unchanged net captures. Supports predator-specific structural effects and warns against treating vegetation as universal feeding support. Not an estimate of a positive vegetation effect on frog prey.
- Kass et al. (2021), [ENMeval 2.0](https://doi.org/10.1111/2041-210X.13628), Methods in Ecology and Evolution 12:1602–1608. [Official package citation](https://jamiemkass.github.io/ENMeval/authors.html).
- Phillips et al. (2017), [Opening the black box: an open-source release of Maxent](https://doi.org/10.1111/ecog.03049), Ecography 40:887–893. Supports MaxEnt/maxnet implementation.

## Placement and verification

- Introduction: water-entry timing can be flexible; stage transitions influence predator exposure.
- Discussion: equal aquatic exposure versus equal developmental age separates vulnerability from cumulative exposure; vegetation changes predator-specific microhabitat interactions; stage overlap can determine the net habitat effect.
- SI S5: source-to-assumption table gives experimental units, endpoints, directions and limits.
- Main Fig. 1: archived Uniform geographic MaxEnt coefficients and fitted conditional ranks; no synthetic field curves.
- Main Fig. 2: regenerate directly from SHA-verified R3 paired bootstrap table.
- Main Fig. 3: G8, G11 and P1 published-to-repository numerical summaries; panel D now also shows the original matched food-web 95% intervals in SI Table S7: [8.59,17.97], [6.25,16.02], [5.47,13.28], [0.78,4.30] percentage points for late/short, late/long, early/short, early/long. No new resampling.
- Separate exploratory entry-timing analyses #193/#194 remain research reference materials. No natural breeding-structure effect reversal is claimed.

## Administrative status

Scientific manuscript/figures/SI can be reviewed together after the reproducible build. Author identities, order, approval, rights-cleared archival deposit and external DOI remain author decisions. This record is not a submission or a data release.
