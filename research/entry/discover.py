"""Find bibliographic leads, never automatically assign ages."""
from pathlib import Path
import json,csv,urllib.request,urllib.parse,time,re,html,collections
root=Path(__file__).parent
pool=list(csv.DictReader(open(root/'pool.csv')))
names=[x['species'] for x in pool]
assert len(set(names))==len(names)==408
hits=set()
audit=[]
def fetch(db,url,group):
    for delay in [.6,3]:
        time.sleep(delay)
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'AnuranTimingResearch/1.0 (https://github.com/zuizui0223/frogcs)'})
            with urllib.request.urlopen(req,timeout=15) as f: data=json.load(f)
            if db=='epmc':
                records=data['resultList']['result']
                total=data['hitCount']
            else:
                records=data['message']['items']
                total=data['message']['total-results']
            for r in records:
                title=r.get('title') or ''
                if isinstance(title,list):title=' '.join(title)
                txt=html.unescape(re.sub('<[^>]+>',' ',title+' '+(r.get('abstractText') or r.get('abstract') or '')))
                if not re.search('hatch|tadpole|larva|nest|oviposi|embryo|flood|eclos|reprodu',txt,re.I):continue
                for sp in group:
                    if not re.search(r'\b'+re.escape(sp)+r'\b',txt,re.I):continue
                    tag=bool(re.search(r'\d+\s*(?:days?|hours?|weeks?|d\b|h\b)',txt,re.I))
                    hits.add((sp,db,r.get('doi') or r.get('DOI') or str(r.get('id')),tag,title.replace('\n',' ')[:250]))
            audit.append([db,group,'ok',total,len(records)])
            return
        except Exception as err: error=str(err)
    audit.append([db,group,error,0,0])
for j in range(0,len(names),8):
    group=names[j:j+8]
    q='('+' OR '.join('"'+n+'"' for n in group)+') AND (hatching OR oviposition OR tadpole OR nest OR embryo)'
    fetch('epmc','https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=q,format='json',resultType='core',pageSize=100)),group)
for genus in sorted(set(n.split()[0] for n in names)):
    group=[n for n in names if n.startswith(genus+' ')]
    fetch('crossref','https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':genus+' frog egg hatching tadpoles reproductive development nest','rows':60,'select':'DOI,title,abstract'}),group)
with open('leads.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['species','index','key','time_token','title'])
    w.writerows(sorted(hits))
Path('audit.json').write_text(json.dumps(audit))
for db in ['epmc','crossref']:
    a=[x for x in audit if x[0]==db and x[2]=='ok']
    print(db,len(a),sum(len(x[1]) for x in a),sum(x[4] for x in a))
print('species with metadata',len(set(x[0] for x in hits)),'time candidates',sum(x[3] for x in hits))
for row in sorted(hits):
    if row[3]:print(row[:4])
