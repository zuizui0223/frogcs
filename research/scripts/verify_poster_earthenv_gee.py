"""Fail-closed EarthEnv GEE candidate verification against all original retained inputs.
No resampling of candidates for prediction; 1-degree aggregation used only for QA.
Run from repository root with a GEE-exported class 8 and class 12 GeoTIFF.
"""
from pathlib import Path
import argparse, json, hashlib, math
import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import from_bounds

def circular_summary(data,transform,lon,lat,radius):
    dx=radius/(111320*math.cos(math.radians(lat)));dy=radius/111320
    raw=from_bounds(lon-dx,lat-dy,lon+dx,lat+dy,transform)
    c0=max(0,math.floor(raw.col_off));c1=min(data.shape[1],math.ceil(raw.col_off+raw.width))
    r0=max(0,math.floor(raw.row_off));r1=min(data.shape[0],math.ceil(raw.row_off+raw.height))
    cols=np.arange(c0,c1);rows=np.arange(r0,r1)
    xs=transform.c+(cols+.5)*transform.a;ys=transform.f+(rows+.5)*transform.e
    distances=((xs[None,:]-lon)*111320*math.cos(math.radians(lat)))**2+((ys[:,None]-lat)*111320)**2
    inside=distances<=radius**2
    values=data[r0:r1,c0:c1]
    valid=inside&(values<=100)
    n=int(valid.sum()); total=int(inside.sum())
    if n==0:return dict(mean=np.nan,sd=np.nan,positive_fraction=np.nan,valid_cells=0,total_cells=total)
    weights=np.broadcast_to(np.cos(np.deg2rad(ys))[:,None],values.shape)[valid]
    vals=values[valid].astype(float);mean=np.average(vals,weights=weights)
    return dict(mean=float(mean),sd=float(np.sqrt(np.average((vals-mean)**2,weights=weights))),
                positive_fraction=float(np.average(vals>0,weights=weights)),valid_cells=n,total_cells=total)

def verify(flooded,water,root,output):
    src=root/'research/results/interaction_species_sdm_20261026'
    sites=pd.read_csv(root/'research/results/naamp_remote_vegetation_20261026/primary_site_landscape_context.csv.gz')
    glob=pd.read_csv(root/'research/results/earthenv_wetland_1deg/earthenv_1deg_landcover_background.csv')
    glob=glob[glob.loncell.between(-125,-67)&glob.latcell.between(24,49)]
    tables={f:pd.read_csv(src/(f+'.csv.gz')) for f in ['naamp_site_environment','background','training_presence_environment']}
    assert len(sites)==4248 and [len(x) for x in tables.values()]==[11947,4000,12717]
    receipt={'status':'FAIL','scope':'candidate match against archived source point samples, 1/3km summary and 1deg area average; does not establish bytewise identity in unsampled native pixels','layers':{}}
    errors=[]
    for name,p,gcol in [('flooded',flooded,'regularly_flooded_vegetation_pct'),('water',water,'open_water_pct')]:
        check={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'point_replay':{},'neighborhood_replay':{}}
        receipt['layers'][name]=check
        with rasterio.open(p) as r:
            t=r.transform;step=1/120
            aligned=(abs((t.c+180)/step-round((t.c+180)/step))<1e-6 and abs((90-t.f)/step-round((90-t.f)/step))<1e-6)
            assert r.crs.to_epsg()==4326 and abs(t.a-step)<1e-10 and abs(t.e+step)<1e-10 and abs(t.b)<1e-12 and abs(t.d)<1e-12 and aligned
            assert r.count==1 and r.nodata==255 and r.dtypes[0]=='uint8'
            assert r.bounds.left<=-125 and r.bounds.right>=-66 and r.bounds.bottom<=24 and r.bounds.top>=50
            data=r.read(1)
            assert np.all((data<=100)|(data==255))
            check['native_transform']=list(t)[:6]
            for key,d in tables.items():
                raw=np.array([float(x[0]) if not np.ma.is_masked(x[0]) else np.nan for x in r.sample(d[['lon','lat']].to_numpy(),masked=True)])
                raw[(raw<0)|(raw>100)]=np.nan
                target=d[name].to_numpy();equal=(raw==target)|(np.isnan(raw)&np.isnan(target))
                check['point_replay'][key]={'n':len(d),'mismatch':int((~equal).sum())}
                if not equal.all():errors.append(f'{name} {key} {int((~equal).sum())} point mismatches')
            for radius in (1000,3000):
                pred=pd.DataFrame([circular_summary(data,t,row.lon,row.lat,radius) for row in sites.itertuples()])
                for metric in pred:
                    original=sites[f'{name}_{radius}m_{metric}'].to_numpy()
                    v=pred[metric].to_numpy();eq=np.isclose(v,original,rtol=0,atol=1e-9,equal_nan=True)
                    check['neighborhood_replay'][f'{radius}m_{metric}']={'n':len(v),'mismatch':int((~eq).sum()),'max_abs':float(np.nanmax(abs(v-original)))}
                    if not eq.all():errors.append(f'{name} {radius} {metric}: {int((~eq).sum())} mismatches')
            agg=np.full((26,59),np.nan,dtype=np.float32)
            reproject(rasterio.band(r,1),agg,src_transform=t,src_crs=r.crs,src_nodata=255,dst_transform=from_origin(-125,50,1,1),dst_crs='EPSG:4326',dst_nodata=np.nan,resampling=Resampling.average)
            v=agg[(49-glob.latcell).to_numpy(),(glob.loncell+125).to_numpy()]
            target=glob[gcol].to_numpy()
            eq=np.isclose(v,target,rtol=0,atol=1e-5,equal_nan=True)
            check['one_degree_replay']={'n':len(v),'mismatch':int((~eq).sum()),'max_abs':float(np.nanmax(abs(v-target)))}
            if not eq.all():errors.append(f'{name} aggregated 1deg: {int((~eq).sum())} mismatches')
    receipt['errors']=errors;receipt['status']='PASS' if not errors else 'FAIL'
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(receipt,indent=2))
    if errors:raise RuntimeError('; '.join(errors))
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('flooded',type=Path);p.add_argument('water',type=Path);p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--receipt',type=Path,default=Path('poster_grid_output/gee_source_audit.json'));a=p.parse_args(); print(json.dumps(verify(a.flooded,a.water,a.root,a.receipt),indent=2))
