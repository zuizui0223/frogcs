"""Academic poster grids from original hash-pinned sources or audited GEE candidates; no spatial interpolation."""
import hashlib,json,math,os,sys,zipfile,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd,rasterio
from rasterio.windows import from_bounds
from shapely.geometry import shape
from shapely import contains_xy
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler,FunctionTransformer
from sklearn.linear_model import LogisticRegression
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Polygon
ROOT=Path.cwd()
SRC=ROOT/'research/results/interaction_species_sdm_20261026'
SITE=ROOT/'research/results/naamp_remote_vegetation_20261026/primary_site_landscape_context.csv.gz'
OUT=ROOT/'poster_grid_output';OUT.mkdir(exist_ok=True)
CACHE=ROOT/'poster_grid_cache';CACHE.mkdir(exist_ok=True)
pins=json.loads((SRC/'environment_receipts.json').read_text())
def retrieve(pin):
    dest=CACHE/pin['url'].rsplit('/',1)[1]
    if not dest.exists():
        for attempt in range(3):
            try:
                request=urllib.request.Request(pin['url'],headers={'User-Agent':'Frogcs-EcologyMacro/1.0'})
                with urllib.request.urlopen(request,timeout=180) as source,dest.open('wb') as f:
                    import shutil;shutil.copyfileobj(source,f)
                break
            except Exception:
                dest.unlink(missing_ok=True)
                if attempt==2:raise
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=pin['sha256']:
        raise ValueError(f'Source digest mismatch: {dest}')
    print("Verified",dest.name,flush=True)
    return dest
gee_flooded=os.environ.get('EARTHENV_GEE_FLOODED')
gee_water=os.environ.get('EARTHENV_GEE_WATER')
gee_receipt=None
water_only=os.getenv('EARTHENV_WATER_ONLY')=='1'
if water_only:
    if gee_flooded or gee_water:
        raise ValueError("Water-only mode requires original SHA256-pinned water")
    zpath=retrieve(pins[0])
    wpath=retrieve(pins[2])
    vpath=None
elif gee_flooded or gee_water:
    assert gee_flooded and gee_water, 'Both GEE source candidates are required'
    from verify_poster_earthenv_gee import verify
    vpath,wpath=Path(gee_flooded),Path(gee_water)
    gee_receipt=verify(vpath,wpath,ROOT,OUT/'gee_source_audit.json')
    assert gee_receipt['status']=='PASS'
    zpath=retrieve(pins[0])
else:
    with ThreadPoolExecutor(max_workers=3) as pool:
        zpath,vpath,wpath=list(pool.map(retrieve,pins))
bio=[1,4,12,15]
with zipfile.ZipFile(zpath) as z:
    paths=[CACHE/f'wc2.1_10m_bio_{b}.tif' for b in bio]
    for p in paths:
        p.write_bytes(z.read(p.name))
paths.append(wpath)
cols=['bio1','bio4','bio12','bio15','water']
taxa=pd.read_csv(SRC/'training_presence_environment.csv.gz')
bg=pd.read_csv(SRC/'background.csv.gz')
site=pd.read_csv(SITE)
env=pd.read_csv(SRC/'naamp_site_environment.csv.gz').set_index('site').loc[site.site]
models=pd.read_json(SRC/'models.json')
models=models[(models.status=='fit')&(models.background=='uniform')&(models.guild.eq('Odonata')|models.species.str.startswith(('Ambystoma ','Notophthalmus ')))]
assert len(models)==11 and len(site)==4248
# Raster-native WorldClim 10 arc-minute pixel centres. Legal domain matches original fit.
with rasterio.open(paths[0]) as r:
    win=from_bounds(-125,24,-66,50,r.transform).round_offsets().round_lengths()
    tr=r.window_transform(win)
    xs=tr.c+(np.arange(int(win.width))+.5)*tr.a
    ys=tr.f+(np.arange(int(win.height))+.5)*tr.e
xx,yy=np.meshgrid(xs,ys)
geom=json.loads((SRC/'us_domain.geojson').read_text())['geometry']; polygon=shape(geom)
mask=contains_xy(polygon,xx,yy)&(xx>=-125)&(xx<=-66)&(yy>=24)&(yy<=50)
xy=np.c_[xx[mask],yy[mask]]
site_xy=env[['lon','lat']].to_numpy()
bg_xy=bg[['lon','lat']].to_numpy()
def sample(p,coordinates):
    with rasterio.open(p) as r:
        a=np.array([float(v[0]) if not np.ma.is_masked(v[0]) else np.nan for v in r.sample(coordinates,masked=True)])
        if r.nodata is not None:a[a==r.nodata]=np.nan
    if p==wpath or p==vpath:a[(a<0)|(a>100)]=np.nan
    return a
all_sites=pd.read_csv(SRC/'naamp_site_environment.csv.gz')
audit=pd.concat([all_sites,bg,taxa],ignore_index=True)
assert len(audit)==28664
raw=sample(wpath,audit[['lon','lat']].to_numpy())
if not np.array_equal(raw,audit.water.to_numpy(),equal_nan=True):
    raise ValueError("EarthEnv water mismatch at archived coordinates")
print("Water replay passed on 28664 records",flush=True)
grid=np.column_stack([sample(p,xy) for p in paths])
# Strict replay catches provider/version/georeferencing differences at every observed and background point.
for p,c in zip(paths,cols):
    for coordinates,saved in ((site_xy,env[c].to_numpy()),(bg_xy,bg[c].to_numpy())):
        a=sample(p,coordinates)
        assert np.array_equal(a,saved),f'Point replay mismatch {p.name} {np.sum(a!=saved)}'
print("Exact replay of five raster values at 8248 observed/background sites",flush=True)
valid=np.isfinite(grid).all(axis=1)
score={}
with threadpool_limits(limits=1):
    for guild,ms in models.groupby('guild'):
        sc=[];pr=[]
        for m in ms.itertuples():
            pres=taxa[taxa.species.eq(m.species)]
            assert (len(pres),len(bg))==(m.cells,m.background_cells)
            X=pd.concat([pres,bg])[cols].to_numpy()
            model=make_pipeline(StandardScaler(),FunctionTransformer(lambda z:np.column_stack([z,z*z])),StandardScaler(),LogisticRegression(C=1,class_weight='balanced',max_iter=2000))
            model.fit(X,np.r_[np.ones(len(pres)),np.zeros(len(bg))])
            ref=np.sort(model.decision_function(bg[cols].to_numpy()))
            def pct(x):return np.searchsorted(ref,model.decision_function(x),side='right')/len(ref)
            a=np.full(len(xy),np.nan);a[valid]=pct(grid[valid]);sc.append(a)
            pr.append(pct(env[cols].to_numpy()))
        score[guild]=np.mean(sc,axis=0),np.mean(pr,axis=0)
V=site.flooded_3000m_mean.to_numpy();Y=site.strong_rate.to_numpy()
def rz(a):
    a=rankdata(a);return (a-a.mean())/a.std()
O,S,v,y=map(rz,[score['Odonata'][1],score['Caudata'][1],V,Y])
b=np.linalg.lstsq(np.column_stack([np.ones(len(y)),O,S,v,O*S,O*v,S*v,O*S*v]),y,rcond=None)[0]
assert np.allclose(b[4:],[-.171,-.086,.062,.042],atol=.001)
print("Interaction coefficients",b[4:],flush=True)
q=site.iloc[370]
if water_only:
    vv=V
else:
    # Actual circular 3 km summaries at raster centres, as in the landscape-context script.
    sys.path.insert(0,str(ROOT/'research/scripts'))
    from naamp_remote_vegetation_context import circular_summary
    with rasterio.open(vpath) as r:
        w=from_bounds(-125.1,23.9,-65.9,50.1,r.transform).round_offsets().round_lengths()
        data=r.read(1,window=w);t=r.window_transform(w)
        vv=np.array([circular_summary(data,t,x,y,3000)['mean'] for x,y in xy],dtype=float)
        test=circular_summary(data,t,q.lon,q.lat,3000)['mean']
        assert np.isclose(test,q.flooded_3000m_mean,atol=1e-10)
    print("3 km vegetation grid complete",flush=True)
def array(vals):
    a=np.full(xx.shape,np.nan);a[mask]=vals;return a
polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
scale=np.cos(np.deg2rad(38))
def xyproj(x,y):return (np.asarray(x)+96)*scale,np.asarray(y)
def make(name,values,colors,vmax=1,points=False):
    cmap=LinearSegmentedColormap.from_list(name,colors)
    fig,ax=plt.subplots(figsize=(3.2,1.87),dpi=300);fig.subplots_adjust(0,0,1,1)
    for poly in polys:
        r=np.asarray(poly[0]);x,y=xyproj(r[:,0],r[:,1])
        ax.add_patch(Polygon(np.c_[x,y],closed=True,facecolor='#f5f8f6',edgecolor='#75939a',linewidth=.48,zorder=1))
    if points:
        order=np.argsort(values);x,y=xyproj(site.lon.to_numpy()[order],site.lat.to_numpy()[order])
        ax.scatter(x,y,c=np.asarray(values)[order],cmap=cmap,vmin=0,vmax=vmax,s=3.2,linewidths=0,zorder=3)
    else:
        xlo,xhi= (xs[0]-tr.a/2+96)*scale,(xs[-1]+tr.a/2+96)*scale
        ax.imshow(array(values),extent=[xlo,xhi,ys[-1]+tr.e/2,ys[0]-tr.e/2],origin='upper',interpolation='nearest',cmap=cmap,vmin=0,vmax=vmax,zorder=2)
        for poly in polys:
            r=np.asarray(poly[0]);x,y=xyproj(r[:,0],r[:,1]);ax.plot(x,y,color='#75939a',lw=.4,zorder=3)
    hx,hy=xyproj(q.lon,q.lat);ax.scatter([hx],[hy],s=90,facecolors='none',edgecolors='#f0a020',linewidths=1.7,zorder=5)
    ax.set_xlim(*xyproj([-126,-65],[0,0])[0]);ax.set_ylim(24,50);ax.set_aspect('equal');ax.axis('off')
    fig.savefig(OUT/(name+'.png'),transparent=True,dpi=300);plt.close(fig)
make('odonata',score['Odonata'][0],['#d0eef2','#62acc8','#126f9c','#25356f'])
make('caudata',score['Caudata'][0],['#eee4f8','#bda4d8','#8b5eb5','#4b2878'])
make('veg',vv,['#e8f0e3','#78b854','#2f7c32','#24452a'],vmax=2.,points=water_only)
make('call',Y,['#23458f','#247eae','#52ba7a','#e6cf35'],points=True)
receipt={'original_predictor_reference_receipts':pins,'earthenv_provenance':'GEE native-grid candidate passed original-data audit' if gee_receipt else ('original water SHA256 verified, flooded from site table only' if water_only else 'original bytewise SHA256 verified'),'gee_audit':gee_receipt,'grid_resolution_arcmin':10,'land_grid_centres':int(len(xy)),'valid_sdm_centres':int(valid.sum()),'vegetation_mode':'archived_site_points' if water_only else 'grid','valid_vegetation_centres':None if water_only else int(np.isfinite(vv).sum()),'water_replay_records':len(audit),'point_replay':8248,'interaction_coefficients':b[4:].tolist(),'example':{'Y':float(q.strong_rate),'O':float(score['Odonata'][1][370]),'S':float(score['Caudata'][1][370]),'V':float(q.flooded_3000m_mean)},'data_scope':'Only derived academic figures; no redistributed source rasters. Grid-centre predictions, not abundance or occupancy. V capped visually at >=2%.'}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt),flush=True)
