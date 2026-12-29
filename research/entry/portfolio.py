"""Bind 213 search keys to the fixed pool and replay species-weighted envelopes."""
import csv,collections,math,statistics
from pathlib import Path
root=Path('research/entry')
out=Path('combined')
out.mkdir(exist_ok=True)
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
def save(name,rows):
    with open(out/name,'w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
pool={r['species']:r['portfolio'] for r in read(root/'pool.csv')}
assert len(pool)==408
keys=(root/'sources213.txt').read_text().splitlines()
assert len(set(keys))==213
prior=read(root/'times.csv')
new=read(root/'additions.csv')
screen=read('inputs/screen.csv')
assert [r['key'] for r in screen]==keys
for r in screen:
    checks=[x['endpoint'] for x in new if x['id']==r['id']]
    r['assessment']='|'.join(checks) if checks else ('review_needed' if r['time_near_event'] else 'not_extracted')
save('screened.csv',screen)
source=[]
def add(sp,lo,hi,kind,citation,tier):
    assert sp in pool
    source.append(dict(species=sp,portfolio=pool[sp],low=float(lo),high=float(hi),kind=kind,source=citation,tier=tier))
for r in prior:
    if r['start']:
        add(r['species'],r['start'],r['end'],r['tier'],r['source'],'entry' if r['tier'] in ('drop','captive','emergence') else 'sensitivity')
for r in new:
    assert r['species'] in pool
    if r['days_low'] and r['endpoint']!='imposed_flood':
        add(r['species'],r['days_low'],r['days_high'],r['endpoint'],keys[int(r['id'])],
            {'water_move':'entry','foam_exit':'entry','gel_exit_conflict':'conflict'}.get(r['endpoint'],'sensitivity'))
for r in read(root/'related.csv'):
    add(r['species'],r['low'],r['high'],'related',r['source'],r['tier'])
save('ages.csv',source)
coverage=[]
for sp,portfolio in pool.items():
    observed=[r['tier'] for r in source if r['species']==sp]
    state=next((t for t in ('entry','sensitivity','conflict') if t in observed),None)
    if state is None:
        state='nest_bound' if any(r['species']==sp and r['tier']=='nest_bound' for r in prior) else 'unknown'
    coverage.append(dict(species=sp,portfolio=portfolio,status=state))
save('coverage408.csv',coverage)
print(collections.Counter(r['status'] for r in coverage))
grid={(r['stage'],int(r['delay'])):float(r['mean']) for r in read(root/'grid.csv')}
def effect(stage,t):
    # Linear interpolation on the reported mean grid, never new web trajectories.
    d=sorted(i for s,i in grid if s==stage)
    a=max(i for i in d if i<=t); b=min(i for i in d if i>=t)
    return grid[stage,a] if a==b else grid[stage,a]+(grid[stage,b]-grid[stage,a])*(t-a)/(b-a)
rows=[]
for scope in ['core','entry','expanded']:
    data=[r for r in source if (r['tier']=='entry' and (scope!='core' or r['kind']!='related')) or (scope=='expanded' and r['tier']=='sensitivity')]
    for grp in sorted(set(r['portfolio'] for r in data)):
        names=sorted(set(r['species'] for r in data if r['portfolio']==grp))
        subset=[[r for r in data if r['species']==s] for s in names]
        means=[statistics.mean((r['low']+r['high'])/2 for r in sets) for sets in subset]
        for anchor in (0,10,20):
            for stage in ['EL','LL','ES','LS']:
                # 2.625 d, earliest entry, maps to 20 + anchor. Ages >133 unsupported.
                base=grid[stage,anchor]
                def average(f):
                    return statistics.mean(statistics.mean(f(r) for r in sets) for sets in subset)
                # For the earlier hatch-only proxy, hold entries before earliest anchor at baseline.
                def score(r,u):
                    t=r['low']+(r['high']-r['low'])*u
                    return effect(stage,anchor+max(0,t-2.625))
                if max(r['high'] for sets in subset for r in sets)+anchor-2.625>130:continue
                rows.append(dict(scope=scope,portfolio=grp,n=len(names),species='|'.join(names),
                  median_species_midpoint=statistics.median(means),anchor=anchor,stage=stage,
                  initial=base,early=average(lambda r:score(r,0)),middle=average(lambda r:score(r,.5)),
                  uniform=average(lambda r:statistics.mean(score(r,(j+.5)/200) for j in range(200))),
                  late=average(lambda r:score(r,1))))
save('portfolio.csv',rows)
for r in rows:
    if r['initial']*r['uniform']<0 and r['stage'] in ['EL','LL']: print('uniform change',r)
