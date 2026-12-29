"""Pair delay envelopes to the archived P1 grid. No pooling across evidence tiers."""
from pathlib import Path
import csv,sys,gzip,collections
root=Path(__file__).parent
out=Path(sys.argv[1])
def read(p):return list(csv.DictReader(open(p)))
def save(fn,rows):
    with (out/fn).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
pool={r['species']:r['portfolio'] for r in read(root/'pool.csv')}
assert len(pool)==408
grid={(r['stage'],int(r['delay'])):r for r in read(out/'grid.csv')}
assert len(grid)==300
effects=collections.defaultdict(dict)
with gzip.open(out/'effects.csv.gz','rt') as f:
    for row in csv.DictReader(f):
        effects[row['stage_design'],int(row['delay'])][row['source_id']]=float(row['effect'])
assert set(effects)==set(grid) and all(len(v)==256 for v in effects.values())
evidence=read(root/'times.csv')
report=[]
status=[]
for sp,portfolio in pool.items():
    records=[r for r in evidence if r['species']==sp]
    status.append(dict(species=sp,portfolio=portfolio,tier='|'.join(sorted(set(r['tier'] for r in records))) or 'unknown'))
assert all(r['species'] in pool for r in evidence)
save('coverage.csv',status)
for r in evidence:
    if not r['start'] or float(r['end'])<=float(r['start']):continue
    width=float(r['end'])-float(r['start'])
    for stage in ['EL','LL','ES','LS']:
        for anchor in [0,10,20,30]:
            if anchor+width>130:continue
            subset=[v for (s,d),v in grid.items() if s==stage and anchor<=d<=anchor+width]
            x=subset[0]
            assert int(x['delay'])==anchor
            sign=lambda v:1 if float(v['low'])>0 else -1 if float(v['high'])<0 else 0
            opposite=[int(v['delay']) for v in subset if float(x['mean'])*float(v['mean'])<0]
            supported=[int(v['delay']) for v in subset if sign(x)*sign(v)<0]
            last=int(subset[-1]['delay'])
            first_vals=effects[stage,anchor]
            last_vals=effects[stage,last]
            switches=sum(first_vals[k]*last_vals[k]<0 and min(abs(first_vals[k]),abs(last_vals[k]))>1e-10 for k in first_vals)
            report.append(dict(species=r['species'],portfolio=pool[r['species']],series=r['series'],tier=r['tier'],width=round(width,3),stage=stage,anchor=anchor,last_grid=subset[-1]['delay'],mean_start=x['mean'],mean_last=subset[-1]['mean'],last_grid_switches=switches,first_mean_flip=min(opposite,default=''),first_pointwise_flip=min(supported,default='')))
save('envelopes.csv',report)
for a in [0,10,20,30]:
    print(a,[(r['species'],r['series'],r['stage'],r['first_pointwise_flip']) for r in report if r['anchor']==a and r['first_pointwise_flip']!=''])
# Independent calendar scenarios, never simultaneous cohorts.
import random,statistics
rng=random.Random(20261229)
boots=[[rng.randrange(256) for i in range(256)] for j in range(2000)]
summary=[]
for width in (45,46):
    for stage in ('EL','LL'):
        ids=sorted(effects[stage,0])
        vals=[statistics.mean(effects[stage,d][k] for d in range(width+1)) for k in ids]
        bs=sorted(sum(vals[i] for i in b)/256 for b in boots)
        x=float(grid[stage,0]['mean'])
        y=float(grid[stage,width]['mean'])
        summary.append(dict(width=width,stage=stage,first=x,last=y,equal_day_average=statistics.mean(vals),low=bs[49],high=bs[1949],late_calendar_share_at_tie=x/(x-y)))
save('calendar_weights.csv',summary)
for stage in ['EL','LL','ES','LS']:
    g=[v for (s,d),v in grid.items() if s==stage and d<=60]
    for k,r in enumerate(g):
        assert k==int(r['delay'])
    print(stage,'first mean change',next((v['delay'] for v in g if float(v['mean'])*float(g[0]['mean'])<0),None))
