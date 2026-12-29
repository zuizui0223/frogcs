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
for i in range(0,213,10):
    q=' OR '.join(('DOI:' if k.startswith('10.') else 'EXT_ID:')+'"'+k+'"' for k in keys[i:i+10])
    data=get('search?'+urllib.parse.urlencode(dict(query=q,format='json',resultType='core',pageSize=100)))
    if data:
        for r in json.loads(data)['resultList']['result']:
            for key in [r.get('doi',''),str(r.get('id',''))]:
                if key:bucket[key.lower()]=r
times=re.compile(r'(?:\d+(?:[.,]\d+)?|one|two|three|four|five|six|seven|eight|nine|ten)\s*(?:h|hours?|d|days?|weeks?)\b',re.I)
event=re.compile(r'hatch|oviposit|laying|laid|flood|nest|emerg|drop into|entry into',re.I)
with open('screen.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['id','key','metadata','abstract','body','time_near_event','pmcid'])
    for i,k in enumerate(keys):
        r=bucket.get(k.lower(),{})
        pmc=r.get('pmcid','')
        abstract=r.get('abstractText','')
        body=''
        if pmc and r.get('isOpenAccess')=='Y':
            xml=get(pmc+'/fullTextXML')
            if xml:
                root=ET.fromstring(xml).find('.//body')
                if root is not None:body=' '.join(root.itertext())
        s=re.sub(r'\s+',' ',abstract+' '+body)
        t=[m.group(0) for m in times.finditer(s) if event.search(s[max(0,m.start()-115):m.end()+115])]
        w.writerow([i,k,int(bool(r)),int(bool(abstract)),int(bool(body)),'|'.join(sorted(set(t))),pmc])
