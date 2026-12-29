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
def process(r):
    if r['pmcid']:
        try:
            u='https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/'+r['pmcid']+'/unicode'
            data=urllib.request.urlopen(u,timeout=12).read()
        except OSError:data=b''
        root=ET.fromstring(data) if data and b'<collection' in data else None
        s=' '.join((t.text or '' for t in root.iter('text'))) if root is not None else ''
    else:
        data=get('search?'+urllib.parse.urlencode(dict(query='DOI:"'+r['key']+'"',format='json',resultType='core')))
        s=json.loads(data)['resultList']['result'][0]['abstractText'] if data else ''
    s=re.sub(r'\s+',' ',s)
    lines=['KEY '+r['id']+' '+str(len(s))]
    for m in re.finditer('|'.join(re.escape(t) for t in r['time_near_event'].split('|')),s):
        x=s[max(0,m.start()-115):m.end()+115]
        if re.search(r'hatch|oviposit|laying|laid|flood|nest|emerg|drop into|entry into',x,re.I):lines.append(x)

    return '\n'.join(lines)
import concurrent.futures
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    for x in pool.map(process,rows):print(x)
