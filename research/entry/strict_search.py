import sys
import csv,re,urllib.parse as up,urllib.request as req,json,time,concurrent.futures as cf
from pathlib import Path
p=Path('research/entry')
pool=list(csv.DictReader(open(p/'pool.csv')))
assert len(pool)==408
old=set((p/'sources213.txt').read_text().lower().splitlines())
out=Path('search_out')
out.mkdir(exist_ok=True)
def ask(url,params):
    try:
        data=json.load(req.urlopen(url+'?'+up.urlencode(params),timeout=12))
        return data.get('results',data.get('resultList',{}).get('result',[])), 'ok'
    except Exception as e:return [],str(e)
def run(job):
    kind,names=job
    q='('+' OR '.join('"'+n+'"' for n in names)+') AND (tadpole OR tadpoles OR hatching OR oviposition OR larvas OR girinos) AND (nest OR flood OR flooded OR hatching OR burrow OR embryos OR ninho)'
    time.sleep(3 if '--retry' in sys.argv else .6)
    if kind=='oa':
        rows,status=ask('https://api.openalex.org/works',{'search':q,'per_page':100,'select':'id,doi,title,abstract_inverted_index,open_access'})
    else:
        rows,status=ask('https://www.ebi.ac.uk/europepmc/webservices/rest/search',{'query':q,'format':'json','resultType':'core','pageSize':100})
    hits=[]
    for r in rows:
        key=(r.get('doi') or r['id']).lower().replace('https://doi.org/','')
        title=r.get('title') or ''
        abstract=r.get('abstractText') or ' '.join(t for _,t in sorted((i,t) for t,ix in (r.get('abstract_inverted_index') or {}).items() for i in ix))
        s=title+' '+abstract
        for name in names:
            if name.lower() not in s.lower():continue
            tokens=re.findall(r'\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*(?:days?|hours?|weeks?|dias?|días?|h)\b',s,re.I)
            hits.append([name,key,title,'|'.join(sorted(set(tokens))),int(key in old),r.get('pmcid',''),kind])
    return [kind,'|'.join(names),status,len(rows),len(hits)],hits
jobs=[]
for group in [True,False]:
    names=[r['species'] for r in pool if ('burrow' in r['portfolio'])==group]
    k=4 if group else 8
    for i in range(0,len(names),k):
        for kind in ['oa','epmc']:jobs.append((kind,names[i:i+k]))
if '--retry' in sys.argv:
    jobs=[('oa',r['species'].split('|')) for r in csv.DictReader(open(p/'strict/queries.csv')) if '429' in r['status']]
with open(out/'queries.csv','w') as a,open(out/'leads.csv','w') as b,cf.ThreadPoolExecutor(1 if '--retry' in sys.argv else 3) as ex:
    u,v=csv.writer(a),csv.writer(b)
    u.writerow(['index','species','status','returned','links'])
    v.writerow(['species','key','title','tokens','old','pmcid','index'])
    for meta,rows in ex.map(run,jobs):
        u.writerow(meta);v.writerows(rows)
