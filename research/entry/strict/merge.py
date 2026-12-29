import csv,collections
from pathlib import Path
p={x['species']:x['portfolio'] for x in csv.DictReader(open('research/entry/pool.csv'))}
sources=['newlit','retry']
q={};d={}
for folder in sources:
 for r in csv.DictReader(open(folder+'/queries.csv')):
    q[r['index'],r['species']]=r['status']
 for r in csv.DictReader(open(folder+'/leads.csv')):
    d[r['species'],r['key']]=r
print(collections.Counter((k[0],v) for k,v in q.items()))
for b in [0,1]:
 x=[r for r in d.values() if not b or 'burrow' in p[r['species']]]
 print(b,len(x),len({r['species'] for r in x}),len({r['key'] for r in x}),len({r['key'] for r in x if r['old']=='0'}),len({r['key'] for r in x if r['tokens']}))
for key,rows in [('burrow',[r for r in d.values() if 'burrow' in p[r['species']]]),('remaining',[r for r in d.values() if 'burrow' not in p[r['species']]])]:
 with open(key+'.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['species','key','old','tokens','pmcid'])
    for r in sorted(rows,key=lambda r:(r['species'],r['key'])):w.writerow([r[k] for k in ['species','key','old','tokens','pmcid']])
