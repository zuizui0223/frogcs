from pathlib import Path
import csv,json,urllib.parse,urllib.request,time,re,xml.etree.ElementTree as ET
keys=Path('research/entry/sources213.txt').read_text().splitlines()
assert len(set(keys))==213
bucket={}
url="https://www.ebi.ac.uk/europepmc/webservices/rest/"
def get(path):
    for pause in (.25,1):
        time.sleep(pause)
        try:
            with urllib.request.urlopen(url+path,timeout=15) as f:return f.read()
        except OSError as e:print(str(e),flush=True)
    return b''

rows=[r for r in csv.DictReader(open('research/entry/distribution/screened.csv')) if r['assessment']=='review_needed']
assert len(rows)==22
for r in rows:
    if r['pmcid']:
        data=get(r['pmcid']+'/fullTextXML')
        root=ET.fromstring(data).find('.//body') if data else None
        s=' '.join(root.itertext()) if root is not None else ''
    else:
        data=get('search?'+urllib.parse.urlencode(dict(query='DOI:"'+r['key']+'"',format='json',resultType='core')))
        s=json.loads(data)['resultList']['result'][0]['abstractText'] if data else ''
    s=re.sub(r'\s+',' ',s)
    print('KEY',r['id'],len(s))
    for m in re.finditer('|'.join(re.escape(t) for t in r['time_near_event'].split('|')),s):
        x=s[max(0,m.start()-115):m.end()+115]
        if re.search(r'hatch|oviposit|laying|laid|flood|nest|emerg|drop into|entry into',x,re.I):print(x)
