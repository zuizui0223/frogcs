"""Analyze package MaxEnt scores using the exact same route bootstrap as R1."""
import sys
from compare import *
d=pd.read_csv(O/'maxnet_site_scores.csv'); q=pd.read_csv(O/'site_scores.csv.gz'); assert d.site.equals(q.site) and d.site.equals(site.site)
assert all(np.isfinite(d[c]).all() for c in d if c!='site')
v=site.flooded_3000m_mean.to_numpy();y=site.strong_rate.to_numpy();r=site.route.to_numpy();blocks=[np.flatnonzero(r==z) for z in sorted(set(r))];rng=np.random.default_rng(20261031);draws=[np.arange(len(r))]+[np.concatenate([blocks[k] for k in rng.integers(len(blocks),size=len(blocks))]) for _ in range(1000)]
rows=[];cors=[]
with threadpool_limits(limits=1):
 for b in ['uniform','target_group']:
  arms={}
  for algo,dd in [('logistic',q),('maxnet_lq',d),('maxnet_default',d)]:
   o,s=[dd[f'{b}_{algo}_{g}'].to_numpy() for g in ['Odonata','Caudata']]
   arms[algo]=np.array([[fit(o[i],s[i],v[i],y[i],r[i],w) for w in [False,True]] for i in draws])
   if algo!='logistic':
    for g in ['Odonata','Caudata']:cors.append([b,algo,g,spearmanr(dd[f'{b}_{algo}_{g}'],q[f'{b}_logistic_{g}']).statistic])
  for a,arr in [*arms.items(),*[(a+'_minus_logistic',arms[a]-arms['logistic']) for a in ['maxnet_lq','maxnet_default']]]:
   for w in [0,1]:
    for j,t in enumerate(terms):
     lo,hi=np.quantile(arr[1:,w,j],[.025,.975]);rows.append([b,a,w,t,arr[0,w,j],lo,hi])
  print('completed',b,flush=True)
pd.DataFrame(rows,columns=['background','algorithm','within_route','term','beta','lo','hi']).to_csv(O/'maxnet_coefficients.csv',index=False)
pd.DataFrame(cors,columns=['background','algorithm','guild','spearman']).to_csv(O/'maxnet_rank_agreement.csv',index=False)
