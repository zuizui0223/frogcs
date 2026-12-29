"""Direct deposition to water drop only. Matched source resampling and range bounds."""
import csv,gzip,numpy as np
from pathlib import Path
p=Path('research/entry')
o=Path('strict_out')
o.mkdir(exist_ok=True)
def read(path):return list(csv.DictReader(open(path)))
def save(name,rows):
    with open(o/name,'w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
pool={r['species']:r['portfolio'] for r in read(p/'pool.csv')}
assert len(pool)==408
ages=[r for r in read(p/'distribution/ages.csv') if r['kind']=='drop' and r['tier']=='entry']
assert all(pool[r['species']]==r['portfolio'] for r in ages)
assert len(ages)==3
save('strict_ages.csv',ages)
burrows=[s for s in pool if 'burrow' in pool[s]]
assert len(burrows)==186
save('strict_status.csv',[dict(species=s,portfolio=pool[s],strict_status='water_drop' if any(r['species']==s for r in ages) else 'no_verified_pair') for s in pool])
print('direct burrows',len(set(burrows)&{x['species'] for x in ages}))
stages=['EL','LL','ES','LS']
g=np.full((4,33,256),np.nan)
for r in csv.DictReader(gzip.open('effects.csv.gz','rt')):
    i=int(r['delay'])
    if i<=32:g[stages.index(r['stage_design']),i,int(r['source_id'])]=float(r['effect'])
assert np.isfinite(g).all()
w=np.random.default_rng(194408).multinomial(256,[1/256]*256,5000)/256
res=[];detail=[]
for extra in [False,True]:
    def dates(port):
        ranges={(int(float(x['low'])),int(float(x['high']))) for x in ages if x['portfolio']==port}
        if extra and port=='foam_leaf_branch':ranges.add((5,7)) # Sayyed 2013, single field nest report
        return sorted({i for l,h in ranges for i in range(l,h+1)})
    for offset in (0,10,20):
        for i,duration in [(0,60),(2,40)]:
            pairs=[(x,y) for x in dates('foam_constructed_leaf') for y in dates('foam_leaf_branch')]
            a=np.array([g[i:i+2,x+offset]-g[i:i+2,y+offset] for x,y in pairs])
            av=a.mean(2)
            z=w@a.reshape(-1,256).T
            z=z.reshape(len(w),len(pairs),2)
            e=z[:,:,0].max(1)
            l=z[:,:,1].min(1)
            m=(z[:,:,1]-z[:,:,0]).min(1)
            r=dict(sayyed=int(extra),laying_day=20+offset,duration=duration,pairs=len(pairs))
            for (x,y),v in zip(pairs,av):
                detail.append(dict(**r,rolled_age=x,multi_age=y,early=v[0],late=v[1]))
            res.append(dict(**r,early_min=av[:,0].min(),early_max=av[:,0].max(),late_min=av[:,1].min(),late_max=av[:,1].max(),
                interaction_min=(av[:,1]-av[:,0]).min(),early_max_upper=np.quantile(e,.975),late_min_lower=np.quantile(l,.025),
                interaction_min_lower=np.quantile(m,.025),all_pairs_reversed_draws=int(((e<0)&(l>0)).sum()),draws=len(w)))
save('bounds.csv',res)
save('day_pairs.csv',detail)
