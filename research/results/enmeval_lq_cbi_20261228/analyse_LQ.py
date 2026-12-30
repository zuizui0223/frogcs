from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
from scipy.optimize import linear_sum_assignment
from threadpoolctl import threadpool_limits
threadpool_limits(1)
s=pd.read_csv('inputs/primary_site_landscape_context.csv.gz').merge(pd.read_csv('inputs/site_wetlands.csv.gz'),on='site',validate='1:1')
assert len(s)==4248 and s.minimum_coverage.min()==1
s['wet']=s.herb_fraction+s.woody_fraction
s['V']=s.flooded_3000m_mean
s['pond']=s.water/100
s['open']=s.water_3000m_mean/100
s['ha']=s.wet*900*np.pi
cl=['bio1','bio4','bio12','bio15']
cov=['pond','open','wet']+cl
grp=np.unique(s.route,return_inverse=True)[1]
def std(a):return (a-a.mean(0))/a.std(0)
def rank(a):return std(rankdata(a,axis=0))

from multiprocessing import get_context
terms=['O:S','O:V','S:V','O:S:V','SV-OV']
Y=rank(s.strong_rate.values)
C=std(s[cov].values)
def coefs(b):return np.concatenate([b[...,3:7],(b[...,5]-b[...,4])[...,None]],axis=-1)

pieces=[]; folds=[]
for j in range(1,23):
    d=pd.read_csv(f'blk/{j}_LQr.csv')
    h=pd.read_csv(f'blk/{j}_LQf.csv')
    cnt=h.groupby('tune.args')[['auc.val','or.10p','cbi.val']].count()
    d['valid']=d['tune.args'].isin(cnt.index[cnt.min(axis=1)==4])
    for k in ['auc.val','or.10p','cbi.val']:
        assert np.allclose(h.groupby('tune.args')[k].mean().reindex(d['tune.args'])[d.valid.values],d.loc[d.valid,k+'.avg'])
    pieces.append(d)
    folds.append(h)
grid=pd.concat(pieces).drop(columns=['delta.AICc','w.AIC'],errors='ignore')
assert len(grid)==110 and grid.valid.all()
grid.to_csv('candidate_metrics.csv',index=False)
pd.concat(folds).to_csv('fold_metrics.csv',index=False)
grid['or.10p.avg']=grid['or.10p.avg'].round(12)
sels=[];sets=[]
for bg in ['uniform','target_group']:
    d=grid[(grid.background==bg)&grid.valid].sort_values(['cbi.val.avg','or.10p.avg','auc.val.avg','ncoef','rm','fc'],ascending=[False,True,False,True,True,True]).groupby('j').head(1)
    assert len(d)==11
    sets.append((bg,'LQ_tuned',d))
    sels.append(d.assign(setting='LQ_tuned'))
pd.concat(sels).to_csv('selected.csv',index=False)
def calc(arg):
 bg,key,d=arg
 a=[]
 for g in ['Odonata','Caudata']:
  z=[]
  for _,r in d[d.guild==g].iterrows():
   v=pd.read_csv(f'blk/{r.j}_{r.fc}v.csv')[r['tune.args']].values
   assert len(v)==len(s)
   z.append(np.rint(v*4000))
  a.append(np.mean(z,axis=0))
 z=np.column_stack(a+[s.V,Y])
 ix=[np.unique(l,return_inverse=True)[1] for l in z.T]
 n=grp.max()+1;counts=np.bincount(grp);out=[]
 for k in range(5):
  rng=np.random.default_rng(20261031+k)
  for i in range(1001):
   if i==0 and k:continue
   rw=np.bincount(rng.integers(n,size=n),minlength=n) if i else np.ones(n)
   w=rw[grp];h=[]
   for j in ix:
    b=np.bincount(j,weights=w);u=(b.cumsum()-.5*b-.5*w.sum())[j];h.append(u/np.sqrt(w@(u*u)/w.sum()))
   o,t,v,y=h
   X=np.column_stack([o,t,v,o*t,o*v,t*v,o*t*v,C,y])
   M=X.T@(X*w[:,None]);u=w@X
   G=np.array([np.bincount(grp,weights=l) for l in X.T])
   def solve(A):return coefs(np.linalg.solve(A[:-1,:-1],A[:-1,-1]))
   F=M-np.outer(u,u)/sum(rw*counts)
   r=[0,1,2,3,4,5,6,14]
   out.append([solve(F[np.ix_(r,r)]),solve(F),solve(M-(G*(rw/counts))@G.T),solve((M-(G*(rw/counts))@G.T)[np.ix_(r,r)])])
 arr=np.array(out)
 print(bg,key,flush=True)
 return [(bg,key,m,t,arr[0,j,k],*np.quantile(arr[1:,j,k],[.025,.975])) for j,m in enumerate(['raw','full','full_route','raw_route']) for k,t in enumerate(terms)]
if __name__=='__main__':
 with get_context('fork').Pool(8) as p:res=p.map(calc,[x for x in sets if x[1]=='LQ_tuned'])
 q=pd.DataFrame([r for a in res for r in a],columns='background setting model term beta lo hi'.split());q.to_csv('formal_effects.csv',index=False)
 print('done',len(q))
