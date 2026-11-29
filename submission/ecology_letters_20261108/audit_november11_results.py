#!/usr/bin/env python3
"""Audit the 11 November supplementary results without rerunning biology.

Independent arithmetic replay of saved source-level scenarios, not independent
field refits, a new hypothesis test, or a new biological simulation.
"""
from __future__ import annotations
import argparse, hashlib, json, os
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
R=ROOT/"research/results"
checks=[]
sources=set()

def read(rel,**kwargs):
    sources.add(rel)
    return pd.read_csv(R/rel,**kwargs)

def check(name, actual, expected, atol=1e-9):
    actual=float(actual); expected=float(expected)
    assert np.isfinite(actual) and abs(actual-expected)<=atol, (name,actual,expected,atol)
    checks.append(dict(name=name,actual=actual,expected=expected,absolute_tolerance=atol))

def close(name, a, b, tol=1e-9):
    check(name,float(np.max(np.abs(np.asarray(a)-np.asarray(b)))),0,tol)

def one(df, **keys):
    for k,v in keys.items():
        df=df.loc[df[k].eq(v)]
    assert len(df)==1, keys
    return df.iloc[0]

def record_table():
    c=read("sdm_flooded_omission_20261111/coefficients.csv")
    terms=["Odonata:Caudata","Odonata:vegetation","Caudata:vegetation","Odonata:Caudata:vegetation"]
    expected=[-.171,-.086,.062,.042]
    for term,value in zip(terms,expected):
        u=one(c,background="uniform",arm="omit_flooded",within_route=0,term=term)
        t=one(c,background="target_group",arm="omit_flooded",within_route=0,term=term)
        check("primary SDM table: "+term,u.beta,value,.0005)
        assert np.sign(u.beta)==np.sign(t.beta)==np.sign(value)
        assert u.lo*u.hi>0
        assert (t.lo*t.hi>0)==(term==terms[0])
        uw=one(c,background="uniform",arm="omit_flooded",within_route=1,term=term)
        tw=one(c,background="target_group",arm="omit_flooded",within_route=1,term=term)
        assert (uw.hi<0)==(term in terms[:2])
        assert tw.lo<=0<=tw.hi
    w=read("annual_nlcd_wetlands_20261111/coefficients.csv")
    for term,value in [("odonate_x_herb",-.080),("odonate_x_woody",-.087),("herb_minus_woody",.007)]:
        x=one(w,background="uniform",scale="standardized_rank",within_route=False,term=term)
        check("NLCD reported rank: "+term,x.estimate,value,.0005)
        assert (x.high<0)==(term!="herb_minus_woody")
    for within in (False,True):
        x=one(w,background="uniform",scale="10_percentage_points",within_route=within,term="herb_minus_woody")
        check("NLCD equal-area contrast within="+str(within),x.estimate,-.151 if within else -.328,.0005)
        assert (x.high<0)==(not within)
    t=one(w,background="target_group",scale="10_percentage_points",within_route=False,term="herb_minus_woody")
    assert t.low<=0<=t.high
    forest=read("forest_use_wetland_species_20261111/forest_traits_44_species.csv")
    assert len(forest)==forest.species.nunique()==44
    for score,n,k in [(0,16,5),(1,15,5),(2,13,11)]:
        q=forest[forest.forest_score.eq(score)]
        check("forest class size "+str(score),len(q),n)
        check("negative woody-minus-herbaceous "+str(score),q.woody_minus_herbaceous.lt(0).sum(),k)
    ft=read("forest_use_wetland_species_20261111/forest_traits_44_results.csv")
    for within in (0,1):
        t=one(ft,scale="rank",within_route=within,component="woody_minus_herbaceous",panel="routes_ge10",metric="slope")
        assert t.low<=0<=t.high and t.complete_route_draws==1000
    b=read("call_to_offspring_20261111/inbo_summary.csv")
    for label,n,sites,rho in [("larva all",241,93,.378),("metamorph all",48,35,.207)]:
        x=one(b,group=label)
        check("INBO count "+label,x.n,n); check("INBO ponds "+label,x.sites,sites)
        check("INBO reported rho "+label,x.rho,rho,.0005)
        assert (x.lo>0)==(label=="larva all")
    x=one(read("call_to_offspring_20261111/inbo_adjusted.csv"),stage="larva",exposure="callers",within_site=True)
    assert x.lo<=0<=x.hi
    return {"scope":"saved coefficient and summary tables; not raw field observations or SDM refits",
            "primary_uniform_four_directions":True,"target_group_only_OS_interval_excludes_zero":True,
            "forest_trait_trend_uncertain_within_routes_and_29_species":True,
            "call_count_within_pond_association_uncertain":True}

def scenarios():
    shards=[read(f"g12_abc_pom_prior_20261107/original_20k/shard_{i:02d}.csv.gz") for i in range(8)]
    d=pd.concat(shards,ignore_index=True)
    assert len(d)==d.draw_id.nunique()==20000
    eps=1e-6
    osn=d.log_OS.lt(-eps); ovn=d.log_OV.lt(-eps)
    four=osn & ovn & d.log_SV.gt(eps) & d.log_OSV.gt(eps)
    check("original OS negative",osn.sum(),5199)
    check("original OV negative",ovn.sum(),9517)
    check("original two-sign subset",(osn&ovn).sum(),1925)
    check("original four-sign subset",four.sum(),794)
    sel=d.loc[osn&ovn].set_index("draw_id")
    # Replay the saved 20-year mean of each original eight-corner seasonal readout.
    x=read("joint_density_history_20261111/season_means.csv.gz")
    keys=["arm","draw_id","vegetation","S_source","D_source"]
    assert len(x)==1925*8*4 and not x.duplicated(keys).any()
    assert set(x.draw_id)==set(sel.index)
    assert set(x.arm)=={"natural","common_frog","matched_predators","both_matched"}
    assert set(x.vegetation)=={0,1} and set(x.S_source)==set(x.D_source)=={.25,2.}
    assert (x[["F_start","F_end"]]>0).all().all()
    def interaction(frame, col):
        q=frame.pivot(index=["arm","draw_id","vegetation"],columns=["S_source","D_source"],values=col)
        assert q.shape==(4*1925*2,4) and q.notna().all().all()
        return q[(2.,2.)]-q[(2.,.25)]-q[(.25,2.)]+q[(.25,.25)]
    x["log_F_start"]=np.log(x.F_start); x["log_F_end"]=np.log(x.F_end)
    x["log_retention"]=x.log_F_end-x.log_F_start
    summary=read("joint_density_history_20261111/interaction_summary.csv").set_index("arm").sort_index()
    for col in ("log_F_start","log_F_end","log_retention","H_D","H_S"):
        vals=interaction(x,col)
        close("carryover replay all arms: "+col,vals.groupby(level="arm").mean().sort_index(),summary[col],1e-10)
        if col=="log_F_start":
            y=vals.xs("natural",level="arm").groupby(level="draw_id").mean()
            close("natural entry interaction versus original selected draw signs",y.sort_index(),sel.log_OS.sort_index(),1e-10)
    check("natural completion interaction",summary.loc["natural","log_F_end"],-.0273,.00005)
    check("equalized frog completion interaction",summary.loc["common_frog","log_F_end"],.0021,.00005)
    check("natural seasonal retention interaction",summary.loc["natural","log_retention"],0,3e-5)
    close("equalized frog entry interaction",summary.loc["common_frog","log_F_start"],0,1e-12)
    a=read("joint_density_history_20261111/annual_account_by_draw.csv.gz")
    cols=["prior_adults","recruit_from_start","recruit_from_season"]
    assert len(a)==1925*2*2 and not a.duplicated(["draw_id","vegetation","S_source"]).any()
    assert set(a.draw_id)==set(sel.index)
    close("annual accounting closes each row",a[cols].sum(axis=1),a.observed,2e-10)
    q=a.set_index(["draw_id","vegetation","S_source"])
    delta=(q.xs(2.,level="S_source")-q.xs(.25,level="S_source")).groupby(level="draw_id").mean().sort_index()
    close("annual entry contrast per draw vs original selected source",delta.observed,sel.log_OS.sort_index(),1e-10)
    means=delta.mean()
    for col,v in [("prior_adults",-.010914),("recruit_from_start",-.006649),("recruit_from_season",-.009712)]:
        check("annual signed components "+col,means[col],v,1e-6)
    check("prior stock plus lagged entry share",(means.prior_adults+means.recruit_from_start)/means.observed,.644,.001)
    # Match original per-source factorial arms, not a new P1 run.
    f=read("frog_arrival_20261109/scenarios.csv.gz",dtype={"arm":str})
    assert len(f)==40960 and not f.duplicated(["f_offset","s_offset","d_offset","stage_design","source_id","arm"]).any()
    idx=["f_offset","s_offset","d_offset","stage_design","source_id"]
    arm=f.pivot(index=idx,columns="arm",values="mean_log_F").sort_index()
    assert set(arm.columns)=={"00","10","01","11"} and arm.notna().all().all()
    vals=(arm["11"]-arm["00"]).groupby(level=idx[:-1]).mean()
    ss=read("frog_arrival_20261109/summary.csv")
    ss=ss[(ss.metric=="mean_log_F")&(ss.contrast=="net")].set_index(["f_offset","s_offset","d_offset","stage"]).sort_index()
    close("frog calendar effects all saved cells",vals.sort_index(),ss["mean"],1e-10)
    for key,v in [((0,0,0,"EL"),.1163),((0,0,0,"LL"),-.1860),((40,0,0,"EL"),-.0452),((40,0,0,"LL"),.0422),((78,78,0,"EL"),.3797),((78,0,78,"EL"),-.2866),((78,78,78,"EL"),.1163)]:
        check("frog calendar "+str(key),vals.loc[key],v,.00005)
    # Single-season pulse outputs: an independent arithmetic comparison of
    # saved matched trajectories, not evidence of natural trophic reversal.
    p=read("reverse_pulse_20261111/pairs.csv.gz")
    pairkeys=["source_id","stage_design","vegetation","s_supply","d_supply","frog_delay","s_delay","d_delay"]
    assert len(p)==81920 and not p.duplicated(pairkeys).any()
    assert p.source_id.nunique()==256
    assert p[["frog_delay","s_delay","d_delay"]].drop_duplicates().shape[0]==10
    metrics=["emerged","next_yago","next_H_DF"]
    z=p[p.reverse_overlap_days.eq(0)]
    assert len(z)>0
    for col in metrics:
        close("reverse pulse stored differences "+col,p[col+"_on"]-p[col+"_off"],p[col+"_difference"],1e-10)
        close("no-emergence-overlap negative control "+col,z[col+"_difference"],0,1e-12)
    assert (p.next_yago_difference<=1e-12).all()
    base=p[(p.frog_delay==0)&(p.s_delay==0)&(p.d_delay==0)&(p.vegetation==0)]
    assert len(base)==4096
    for col,v in [("emerged_off",.814),("emerged_on",.686),("next_yago_off",1.589),("next_yago_on",1.486),("next_H_DF_off",.436),("next_H_DF_on",.415)]:
        check("reverse pulse baseline "+col,base[col].mean(),v,.0005)
    q=p.groupby(["frog_delay","s_delay","d_delay","vegetation"])[[m+"_"+k for m in metrics for k in ("off","on","difference")]].mean().sort_index()
    r=read("reverse_pulse_20261111/calendar_summary.csv").set_index(["frog_delay","s_delay","d_delay","vegetation"]).sort_index()
    close("reverse pulse all 20 calendar-vegetation means",q,r[q.columns],1e-10)
    return {"scope":"independent arithmetic reaggregation of archived scenario/season/pair outputs; no model rerun",
            "two_sign_selected_draws":int(len(sel)),"four_sign_original_draws":int(four.sum()),
            "seasonal_replay_rows":int(len(x)),"annual_account_rows":int(len(a)),
            "frog_calendar_scenarios":int(len(f)),"reverse_pulse_pairs":int(len(p))}

def main(out):
    result={"status":"EL_NEW_SOURCE_REAGGREGATION_QA_PASS",
            "head_commit":os.getenv("GITHUB_SHA","local"),
            "reported_table_checks":record_table(),"scenario_reaggregation":scenarios(),
            "scientific_simulations_rerun":0,"raw_observation_refit_performed":False,
            "natural_mechanism_validated":False,"coauthor_approval":False,"journal_submitted":False}
    result["checks"]=checks; result["numeric_check_count"]=len(checks)
    result["source_hashes"]={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in sorted(sources)}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print("EL_NEW_SOURCE_REAGGREGATION_QA_PASS",len(checks),"numeric checks;",result["scenario_reaggregation"],flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--out",type=Path,required=True)
    main(parser.parse_args().out)
