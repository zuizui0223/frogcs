"""Same species draws and source IDs across predator calendars."""
import numpy as np
import csv,gzip
from pathlib import Path
d=Path('research/entry/distribution')
ages=list(csv.DictReader(open(d/'ages.csv')))
grid=list(csv.DictReader(gzip.open("effects.csv.gz","rt")))
days=np.unique([int(x['delay']) for x in grid])
stages=['EL','LL','ES','LS']
g=np.full((4,len(days),256),np.nan)
for r in grid:g[stages.index(r['stage_design']),np.searchsorted(days,int(r['delay'])),int(r['source_id'])]=float(r['effect'])
assert np.isfinite(g).all()
rng=np.random.default_rng(408)
B=5000
w=rng.multinomial(256,[1/256]*256,B)/256
def series(r,a):
    t=a+np.maximum(0,float(r['low'])+(np.arange(200)+.5)/200*(float(r['high'])-float(r['low']))-2.625)
    assert t.max()<=days[-1]
    j=np.searchsorted(days,t).clip(1,len(days)-1)
    f=((t-days[j-1])/(days[j]-days[j-1]))[None,:,None]
    return (g[:,j-1]*(1-f)+g[:,j]*f).mean(1)
def group(label,tier,n):
    rs=[x for x in ages if x['portfolio']==label and x['tier']==tier]
    names=sorted(set(x['species'] for x in rs))
    assert len(names)==n
    p=rng.multinomial(n,[1/n]*n,B)/n
    for a in [0,10]:
        X=np.array([np.mean([series(x,a) for x in rs if x['species']==sp],axis=0) for sp in names])
        yield X.mean((0,2)),np.einsum('bi,ijk,bk->bj',p,X,w,optimize=True)
prior=list(csv.DictReader(open(d/'contrasts.csv')))
with open('interaction.csv','w') as f:
    writer=csv.writer(f)
    writer.writerow(['anchor','duration','early','late','late_minus_early','lo','hi','early_negative_late_positive_fraction'])
    for a,(x,X),(y,Y) in zip([0,10],group('nonfroth_constructed_burrow','sensitivity',6),group('foam_leaf_branch','entry',8)):
        z=x-y
        assert np.allclose(z,[float(r['burrow_minus_branch']) for r in prior if int(r['anchor'])==a])
        for i,dur in [(0,60),(2,40)]:
            e,l=(X-Y)[:,i:i+2].T
            writer.writerow([a,dur,z[i],z[i+1],z[i+1]-z[i],*np.quantile(l-e,[.025,.975]),np.mean((e<0)&(l>0))])
