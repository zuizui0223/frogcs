"""Compute marginal illustrative predictions from the SAME primary geographic model.
Run after fit_LQ.R and analyse_LQ.py in the analysis directory.
Only aggregate coefficients, predictions and support summaries are written.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
threadpool_limits(1)
s=pd.read_csv('inputs/primary_site_landscape_context.csv.gz').merge(pd.read_csv('inputs/site_wetlands.csv.gz'),on='site',validate='1:1')
assert len(s)==4248 and s.minimum_coverage.min()==1
d=pd.read_csv('selected.csv').query("background=='uniform'")
assert len(d)==11
a=[]
for g in ['Odonata','Caudata']:
    z=[]
    for _,r in d[d.guild==g].iterrows():
        v=pd.read_csv(f"blk/{r.j}_{r.fc}v.csv")[r['tune.args']].values
        assert len(v)==len(s)
        z.append(np.rint(v*4000))
    a.append(np.mean(z,axis=0))
raw=np.column_stack(a+[s.flooded_3000m_mean.values,s.strong_rate.values])
grp=np.unique(s.route,return_inverse=True)[1];n=grp.max()+1
assert n==432
ix=[np.unique(l,return_inverse=True)[1] for l in raw.T]
def stdrank(w):
    h=[]
    for j in ix:
        b=np.bincount(j,weights=w)
        u=(b.cumsum()-.5*b-.5*w.sum())[j]
        h.append(u/np.sqrt(w@(u*u)/w.sum()))
    return h
def design(o,t,v):
    return np.column_stack([np.ones_like(o),o,t,v,o*t,o*v,t*v,o*t*v])
o,t,v,y=stdrank(np.ones(len(s)))
pos=raw[:,2]>0
low=float(v[~pos][0]); high_raw=float(np.sort(raw[pos,2])[pos.sum()//2])
high=float(v[raw[:,2]==high_raw][0])
# Select shared central x support (10th–90th percentiles within each
# vegetation-presence stratum and +/-0.35 SD of the other guild's rank).
support=[]
for guild,axis,other in [('Odonata',o,t),('Caudata',t,o)]:
    for level,mask in [('zero',~pos),('positive',pos)]:
        m=mask&(np.abs(other)<=.35)
        lo,hi=np.quantile(axis[m],[.1,.9])
        support.append(dict(guild=guild,vegetation_stratum=level,n=int(m.sum()),q10=float(lo),q90=float(hi)))
xlo=np.ceil(max(q['q10'] for q in support)*20)/20
xhi=np.floor(min(q['q90'] for q in support)*20)/20
assert xhi>xlo
x=np.linspace(xlo,xhi,81)
pred=[];rows=[]
for guild in ['Odonata','Caudata']:
    for level,rv,zv in [('zero',0.,low),('positive_median',high_raw,high)]:
        a,b=(x,np.zeros_like(x)) if guild=='Odonata' else (np.zeros_like(x),x)
        pred.append(design(a,b,np.full_like(x,zv)))
        rows.extend(dict(guild=guild,vegetation=level,vegetation_raw=rv,vegetation_rank=zv,other_guild_rank=0.,suitability_rank=float(xx)) for xx in x)
P=np.concatenate(pred)
B=[];nrows=len(s)
for k in range(5):
    rng=np.random.default_rng(20261031+k)
    for i in range(1001):
        if i==0 and k:continue
        rw=np.bincount(rng.integers(n,size=n),minlength=n) if i else np.ones(n)
        w=rw[grp];o,t,v,y=stdrank(w)
        X=design(o,t,v)
        B.append(np.linalg.solve(X.T@(X*w[:,None]), X.T@(w*y)))
B=np.asarray(B)
assert len(B)==5001
f=pd.read_csv('formal_effects.csv').query("background=='uniform' and model=='raw'").set_index('term')
calc=np.r_[B[0,4:8],B[0,6]-B[0,5]]
ci=np.quantile(np.column_stack([B[1:,4:8],B[1:,6]-B[1:,5]]),[.025,.975],axis=0)
assert np.allclose(calc,f.loc[['O:S','O:V','S:V','O:S:V','SV-OV'],'beta'],atol=1e-10)
assert np.allclose(ci[0],f.loc[['O:S','O:V','S:V','O:S:V','SV-OV'],'lo'],atol=1e-10)
assert np.allclose(ci[1],f.loc[['O:S','O:V','S:V','O:S:V','SV-OV'],'hi'],atol=1e-10)
p=B@P.T
out=pd.DataFrame(rows);out['estimate']=p[0];out['lo'],out['hi']=np.quantile(p[1:],[.025,.975],axis=0)
out.to_csv('geographic_prediction_curves.csv',index=False)
summary=[]
for guild,i,j in [('Odonata',1,5),('Caudata',2,6)]:
    for level,z in [('zero',low),('positive_median',high)]:
        v=B[:,i]+B[:,j]*z
        summary.append(dict(guild=guild,vegetation=level,slope=float(v[0]),lo=float(np.quantile(v[1:],.025)),hi=float(np.quantile(v[1:],.975))))
    v=B[:,j]*(high-low)
    summary.append(dict(guild=guild,vegetation='positive_minus_zero',slope=float(v[0]),lo=float(np.quantile(v[1:],.025)),hi=float(np.quantile(v[1:],.975))))
pd.DataFrame(summary).to_csv('geographic_prediction_slopes.csv',index=False)
outmeta=dict(n_sites=len(s),n_routes=int(n),bootstrap=5000,vegetation_zero_count=int((~pos).sum()),vegetation_positive_count=int(pos.sum()),vegetation_positive_median_observed=high_raw,vegetation_zero_rank=low,vegetation_positive_rank=high,other_guild_rank=0,range=[float(xlo),float(xhi)],support=support,coefficient_replay_max_abs=float(np.max(abs(calc-f.loc[['O:S','O:V','S:V','O:S:V','SV-OV'],'beta'].values))),bootstrap_ci_replay_max_abs=float(np.max(abs(ci-f.loc[['O:S','O:V','S:V','O:S:V','SV-OV'],['lo','hi']].values.T))))
Path('geographic_prediction_receipt.json').write_text(json.dumps(outmeta,indent=2)+'\n')
print(json.dumps(outmeta,indent=2));print(pd.DataFrame(summary))
