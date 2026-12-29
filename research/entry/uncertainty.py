import numpy as np,csv,gzip
from pathlib import Path
d=Path('research/entry/distribution')
def read(f):return list(csv.DictReader(open(d/f)))
grid=list(csv.DictReader(gzip.open("effects.csv.gz","rt")))
ages=read("ages.csv")
rng=np.random.default_rng(194)
B=5000
out=[]
series={}
for stage in ['EL','LL','ES','LS']:
    days=np.unique([int(x['delay']) for x in grid])
    webs=np.full((len(days),256),np.nan)
    for x in grid:
        if x['stage_design']==stage:webs[np.searchsorted(days,int(x['delay'])),int(x['source_id'])]=float(x['effect'])
    assert np.isfinite(webs).all()
    weights=rng.multinomial(256,[1/256]*256,B)/256
    for row in read('portfolio.csv'):
        if row['stage']!=stage or row['scope']=='core':continue
        n=int(row['n'])
        a=int(row['anchor'])
        base=webs[np.searchsorted(days,a)]
        def calc(x):
            t=a+np.maximum(0,float(x['low'])+(np.arange(200)+.5)/200*(float(x['high'])-float(x['low']))-2.625)
            j=np.searchsorted(days,t,side='right').clip(1,len(days)-1)
            f=((t-days[j-1])/(days[j]-days[j-1]))[:,None]
            return (webs[j-1]*(1-f)+webs[j]*f).mean(0)
        sp=np.array([np.mean([calc(x) for x in ages if x['species']==name and (x['tier']=='entry' or row['scope']=='expanded')],axis=0) for name in row['species'].split('|')])
        assert abs(sp.mean()-float(row['uniform']))<1e-10
        A=weights@base
        S=weights@sp.T
        P=rng.multinomial(n,[1/n]*n,B)/n
        R=(P*S).sum(1)
        series[stage,row["scope"],row["portfolio"],a]=(sp.mean(),R)
        y={k:row[k] for k in ['scope','portfolio','n','anchor','stage']}
        for label,v,z in [('base',base.mean(),A),('end',sp.mean(),R),('change',sp.mean()-base.mean(),R-A)]:
            y[label]=v
            y[label+'_lo'],y[label+'_hi']=np.quantile(z,[.025,.975])
        y['direction_frequency']=np.mean((A*base.mean()>0)&(R*base.mean()<0))
        y['opposed_intervals']=int(y['base_lo']>0 and y['end_hi']<0 or y['base_hi']<0 and y['end_lo']>0)
        out.append(y)
with open('uncertainty.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print(len(out),sum(r['opposed_intervals'] for r in out))

pairs=[]
for a in [0,10]:
    for stage in ['EL','LL','ES','LS']:
        u,U=series[stage,'entry','foam_leaf_branch',a]
        v,V=series[stage,'expanded','nonfroth_constructed_burrow',a]
        lo,hi=np.quantile(V-U,[.025,.975])
        pairs.append([a,stage,u,v,v-u,lo,hi])
with open('contrasts.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['anchor','stage','foam_branch_entry8','nonfoam_burrow_proxy6','burrow_minus_branch','lo','hi'])
    w.writerows(pairs)
