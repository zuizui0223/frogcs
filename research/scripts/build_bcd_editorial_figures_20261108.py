"""Source-backed B/C/D editorial figure composites. NO new ecological analysis.
Reads frozen INBO/USGS outputs, checks historical signed C coefficients,
and plots already-audited model numeric summaries. Never infer mechanism from calls.
"""
from pathlib import Path
import hashlib
import json
import shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/"editorial"/"figures"
INBO = ROOT/"research/results/part2_inbo_hyla_g1/observed_results.json"
USGS = ROOT/"research/results/g18_USGS_original_stage_observation_20261108/audited/G18_USGS_INDEPENDENT_STAGE_OBSERVATION_RESULT.json"
S_C = ROOT/"research/manuscript/TWO_PART_MANUSCRIPT_DRAFT_2026-10-26.md"
P1 = ROOT/"research/P1_VEGETATION_BENEFIT_RESULT_2026-11-06.md"
G11 = ROOT/"research/G11_DISJOINT_STRUCTURE_HOLDOUT_VERIFIED_RESULT_2026-11-07.md"
G8 = ROOT/"research/G8_27RATE_VERIFIED_RESULT_2026-11-07.md"

def req(ok,msg):
    if not ok:raise AssertionError(msg)

def style():
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.titlesize":11,
                         "axes.labelsize":9,"axes.spines.right":False,
                         "axes.spines.top":False,"figure.dpi":180})

def figure1(out):
    inbo=json.loads(INBO.read_text());usgs=json.loads(USGS.read_text())
    ctext=S_C.read_text()
    req(inbo["complete_case_site_years"]==245 and inbo["independent_site_ids"]==93,"INBO source data changed")
    req(usgs["same_event"]["source_sites"]==64 and usgs["same_event"]["matched_species"]==13,"USGS source data changed")
    req(usgs["same_event"]["in_call_and_larva"]==45 and usgs["same_event"]["in_larva_only"]==125,
        "Original USGS paired counts changed")
    for coeff in ["−0.166","−0.087","−0.086","−0.064"]:
        req(coeff in ctext,"Historical observational rank model coeff unsupported: "+coeff)
    m0=inbo["models"]["M0_time_hydrology_recording"]["held_out_site_group_brier"]
    m1=inbo["models"]["M1_add_prior_chorus"]["held_out_site_group_brier"]
    t0=inbo["temporal_2024_2025_validation"]["models"]["M0"]["brier"]
    t1=inbo["temporal_2024_2025_validation"]["models"]["M1"]["brier"]
    req(abs(m0-0.258227)<1e-5 and abs(m1-0.242712)<1e-5 and t1>t0,"INBO source gate")
    pa=usgs["same_event"]["larva_detection_given_in_call"]
    pn=usgs["same_event"]["larva_detection_given_in_nocall"]
    req(abs(pa-45/860)<1e-12 and abs(pn-125/12842)<1e-12,"USGS ratio reconstruction")

    style()
    fig, axes=plt.subplots(2,2,figsize=(12.2,8.7),constrained_layout=True)
    # A: two genuinely different predictive validation settings
    ax=axes[0,0]
    names=["93-site geographic holdout", "2024–25 future-year holdout"]
    baseline=np.array([m0,t0]);plus=np.array([m1,t1])
    y=np.array([1,0])
    for yi,b,c in zip(y,baseline,plus):
        ax.plot([b,c],[yi,yi],lw=1.8,color="0.65",zorder=1)
    ax.scatter(baseline,y,s=70,marker="s",label="Timing/effort only",zorder=2)
    ax.scatter(plus,y,s=85,marker="o",label="+ earlier calling",zorder=2)
    ax.set_yticks(y,names);ax.set_xlim(0.20,0.39)
    ax.set_xlabel("Brier loss (lower is better)")
    ax.set_title("A   INBO: adult calling → later larval detection",loc="left",weight="bold")
    ax.legend(frameon=False,loc="upper right",fontsize=8)
    # INBO denominators and negative forward-year transfer are in the caption.
    # B: source observation probabilities, no survival inference
    ax=axes[0,1]
    vals=[pn,pa];labs=["No call\n(n=12,842)","Adult call\n(n=860)"]
    ax.bar([0,1],np.array(vals)*100,width=.55,alpha=.76)
    for i,val in enumerate(vals):
        ax.text(i,val*100+.18,f"{val*100:.2f}%",ha="center",va="bottom",fontsize=10)
    ax.set_xticks([0,1],labs);ax.set_ylabel("Same-sample larval detection (%)")
    ax.set_ylim(0,7.4);ax.set_title("B   USGS: independent co-detection",loc="left",weight="bold")
    ax.text(.02,.98,"13 frog species; 64 sites; not survival.",transform=ax.transAxes,
            va="top",ha="left",fontsize=8,color="0.25")
    # C: published original pre-G1 historical rank-interaction table
    ax=axes[1,0]
    groups=["Odonata × Caudata","Odonata × landscape V"]
    data={"Uniform":([-0.166,-0.087],[-0.229,-0.124],[-0.108,-0.048]),
          "Target-group":([-0.086,-0.064],[-0.151,-0.115],[-0.023,-0.014])}
    for z,(name,(v,lo,hi)) in enumerate(data.items()):
        yi=np.array([1,0])+(0.09 if z==0 else -0.09)
        v=np.array(v);lo=np.array(lo);hi=np.array(hi)
        ax.errorbar(v,yi,xerr=np.vstack((v-lo,hi-v)),fmt="o",capsize=3,ms=5,label=name)
    ax.axvline(0,lw=1,color="0.4")
    ax.set_xlim(-.27,.03);ax.set_yticks([1,0],groups)
    ax.set_xlabel("Signed rank-regression coefficient (95% route-bootstrap interval)")
    ax.set_title("C   Continental acoustic associations",loc="left",weight="bold")
    ax.legend(frameon=False,fontsize=8,loc="lower left")
    # D: rank correlations by caudate tertile from original field source
    ax=axes[1,1]
    names=["Whole-region contrast","Within-route contrast"]
    vals={"Uniform":([-0.385,-0.122],[-0.509,-0.199],[-0.240,-0.034]),
          "Target-group":([-0.179,-0.072],[-0.328,-0.183],[-0.029,0.023])}
    for z,(name,(v,lo,hi)) in enumerate(vals.items()):
        yi=np.array([1,0])+(0.09 if z==0 else -0.09)
        v=np.array(v);lo=np.array(lo);hi=np.array(hi)
        ax.errorbar(v,yi,xerr=np.vstack((v-lo,hi-v)),fmt="o",capsize=3,ms=5,label=name)
    ax.axvline(0,lw=1,color="0.4")
    ax.set_xlim(-.6,.15);ax.set_yticks([1,0],names)
    ax.set_xlabel("High-minus-low Caudata Spearman contrast (95% interval)")
    ax.set_title("D   Odonata–calling correlation varies with Caudata",loc="left",weight="bold")
    ax.legend(frameon=False,fontsize=8,loc="lower left")
    fig.suptitle("Stage observations justify a mechanistic question; continental calling indicates context, not predation",
                 y=1.02,fontsize=12,weight="bold")
    fig.savefig(out/"Figure1_BC_StageAndContinentalContext_EDITORIAL.png",dpi=210,bbox_inches="tight")
    plt.close(fig)

def figure2(out):
    """Redraw the four original panels from their archived paired bootstrap table."""
    source = ROOT / "research/results/submission_frozen_sources_20261106/R3/paired_2x2_source_background_95MC.csv"
    req(hashlib.sha256(source.read_bytes()).hexdigest() ==
        "b9ed586fa722587bf2c38b847a4584b94a3a23ce51bd5d355c82e3938e717588",
        "Frozen 256-web bootstrap source differs from the submission archive")
    table = pd.read_csv(source, dtype={"context": str})
    rows = table.set_index(["metric", "contrast", "context"], verify_integrity=True)
    req(len(rows) == 480, "Incomplete paired bootstrap table")

    schedules = ["Late / short\nodonates 40 d", "Late / short\nodonates 60 d",
                 "Early / long\nodonates 60 d", "Pooled"]
    arms = [("00", "Neither function", "#525761", "o"),
            ("10", "Frog refuge", "#0072B2", "s"),
            ("01", "Odonate feeding support", "#D55E00", "^"),
            ("11", "Both functions", "#008369", "D")]
    keys = ("0", "1", "2", "pooled")

    def draw(ax, metric, contrast, contexts, *, offset=0, scale=1, **kwargs):
        selected = rows.loc[[(metric, contrast, context) for context in contexts]]
        req(selected["n_source_backgrounds"].eq(256).all(),
            "Plotted interval must resample all 256 food webs")
        values = selected[["mean", "ci95_low", "ci95_high"]].to_numpy() * scale
        mean, lower, upper = values.T
        ax.errorbar(np.arange(len(contexts)) + offset, mean,
                    yerr=np.vstack((mean - lower, upper - mean)), capsize=3,
                    linestyle="none", markersize=5, linewidth=1.2, **kwargs)

    style()
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.9))
    fig.subplots_adjust(left=.085, right=.985, bottom=.16, top=.84, wspace=.20, hspace=.39)
    a, b, c, d = axes.flat
    for i, (arm, label, color, marker) in enumerate(arms):
        draw(a, "accepted", "arm_rate_" + arm, keys, offset=.16 * (i - 1.5),
             scale=100, marker=marker, color=color, label=label)
    for arm, offset in [("00", -.095), ("11", .095)]:
        _, _, color, marker = next(item for item in arms if item[0] == arm)
        draw(c, "D_F_hazard_share_V1_S2_D2", "arm_rate_" + arm, keys[:3],
             offset=offset, scale=100, color=color, marker=marker)
    draw(b, "accepted", "factorial_synergy", keys, scale=100, color="#2C5064", marker="o")
    draw(d, "mean_log_F_B", "both_minus_neither", keys, color="#2C5064", marker="o")

    titles = ["A   Compatibility across vegetation treatments", "B   Interaction between vegetation functions",
              "C   Odonate share of seasonal predation hazard", "D   Net effect on aquatic frog abundance"]
    ylabels = ["Model scenarios matching all four signs (%)", "Nonadditive effect (percentage points)",
               "Share of per-frog hazard (%)", "Change in mean log frog cohort (both − neither)"]
    for ax, title, ylabel in zip(axes.flat, titles, ylabels):
        count = 3 if ax is c else 4
        ax.set_xticks(range(count), schedules[:count], fontsize=9)
        ax.set_xlim(-.48, count - .52)
        ax.set_title(title, loc="left", weight="bold", pad=8)
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", alpha=.18)
        ax.set_axisbelow(True)
    for ax in (b, d):
        ax.axhline(0, color="0.42", linewidth=1)
    a.set_ylim(-1, 29)
    c.set_ylim(0, 100)
    handles, labels = a.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5,.969), ncol=4, frameon=False)
    fig.suptitle("Vegetation functions, predator schedules and frog cohorts", fontsize=13, weight="bold", y=.989)
    fig.text(.085, .061, "Schedules give salamander arrival / aquatic duration, followed by odonate aquatic duration. "
             "Frog and odonate arrival were fixed at day 20.", fontsize=9)
    fig.text(.085, .030, "Points show means across 256 model food webs. Bars show 95% paired bootstrap intervals. "
             "Panel C uses vegetation present and both predator supplies high.", fontsize=9)
    fig.savefig(out / "Figure2_VegetationAndPredatorHazards_EDITORIAL.png", dpi=210, bbox_inches="tight")
    plt.close(fig)


def figure3(out):
    style()
    for f,val in [(P1,"124"),(G8,"2.705"),(G11,"2.754")]:
        req(val in f.read_text(),f"Unverified original model summary: {val}")
    fig,axes=plt.subplots(2,2,figsize=(12.2,8.4),constrained_layout=True)
    ax=axes[0,0]
    x=np.arange(2)
    y=np.array([2.705,2.754])
    low=np.array([2.021,2.083]);high=np.array([3.410,3.434])
    ax.errorbar(x,y,yerr=np.vstack([y-low,high-y]),fmt="o",capsize=4,ms=8)
    ax.set_xticks(x,["First 256 food webs", "Second 256 food webs"])
    ax.set_xlim(-.30, 1.30)
    ax.set_ylabel("Change in four-sign compatibility (percentage points)")
    ax.axhline(0,color="0.45",linewidth=1)
    ax.set_ylim(-1,5);ax.set_title("A   Vegetation increases pattern compatibility",loc="left",weight="bold")
    ax=axes[0,1]
    y=np.array([-.04030,-.04125]);low=np.array([-.04918,-.05018]);hi=np.array([-.03109,-.03202])
    ax.errorbar(x,y,yerr=np.vstack([y-low,hi-y]),fmt="o",capsize=4,ms=8)
    ax.set_xticks(x,["First 256 food webs", "Second 256 food webs"])
    ax.set_xlim(-.30, 1.30)
    ax.axhline(0,color="0.45",linewidth=1)
    ax.set_ylabel("Change in mean log aquatic frog cohort")
    ax.set_ylim(-.065,.015)
    ax.set_title("B   The same intervention decreases abundance",loc="left",weight="bold")
    ax=axes[1,0]
    groups=["Late/short","Late/long","Early/short","Early/long"]
    y=np.array([-.1864,-.1860,.0021,.1163])
    low=np.array([-.2266,-.2271,-.0264,.0787])
    hi=np.array([-.1464,-.1463,.0317,.1560])
    ax.errorbar(range(4),y,yerr=np.vstack((y-low,hi-y)),fmt="o",capsize=3,ms=7)
    ax.axhline(0,color="0.45",lw=1);ax.set_xticks(range(4),groups,rotation=18)
    ax.set_ylabel("Change in mean log aquatic frog cohort (both − neither)")
    ax.set_title("C   Salamander arrival × aquatic duration reverses benefit",loc="left",weight="bold")
    ax=axes[1,1]
    y=np.array([13.28,10.94,9.38,2.34])
    low=np.array([8.59,6.25,5.47,.78]); hi=np.array([17.97,16.02,13.28,4.30])
    ax.errorbar(range(4),y,yerr=np.vstack((y-low,hi-y)),fmt="o",capsize=3,ms=7)
    ax.axhline(0,color="0.45",lw=1)
    ax.set_xticks(range(4),groups,rotation=18)
    ax.set_ylabel("Change in four-sign compatibility (percentage points)")
    ax.set_ylim(-1,21)
    ax.set_title("D   Largest benefit yields smallest signature gain",loc="left",weight="bold")
    ax.text(.02,.98,"Late/short to early/long: 124 of 256 webs switched from\nloss to benefit; none reversed.",
            transform=ax.transAxes,va="top",fontsize=8,bbox={"facecolor":"white","alpha":.8,"edgecolor":"none"})
    fig.suptitle("Effects of vegetation across food webs and salamander schedules",
                 y=1.02,fontsize=12,weight="bold")
    fig.savefig(out/"Figure3_D_RateAndDevelopment_EDITORIAL.png",dpi=210,bbox_inches="tight")
    plt.close(fig)

def main(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    figure1(out);figure2(out);figure3(out)
    # Original figures preserved byte-identically for source comparison.
    shutil.copyfile(BASE/"Figure2_InteractionSignature_VsFrogAbundance.png",
                    out/"Figure2_D_OriginalVegetationMechanism_AUDITED.png")
    shutil.copyfile(BASE/"Figure4_GenuineFinitePopulation_R4.png",
                    out/"Supplementary_Figure_S5_OriginalR4_AUDITED.png")
    receipt={
        "status":"BCD_EDITORIAL_FIGURES_SOURCE_BACKED_NO_NEW_ANALYSIS",
        "source_stage_B":"original INBO 93-site/245-year and USGS 64-site/13-species source data",
        "C_signed_coefficients":"research/manuscript/TWO_PART_MANUSCRIPT_DRAFT_2026-10-26.md",
        "G8_G11_P1":"original independently audited model outputs, figures are summaries not refits",
        "Mohonk_specific_numerators_plotted":False,
        "main_figures":3,
        "R4_main_figure_relocated_to_S5":True,
        "figure_sha256":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.png"))},
    }
    (out/"BCD_FIGURE_SOURCE_AND_BYTES_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print("BCD_SOURCE_BACKED_FIGURES_COMPLETE",len(receipt["figure_sha256"]))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    main(p.parse_args().out)
