"""Five entry pulses, shared predators, one seasonal input. See distribution README."""
from numba import njit, prange
from frog_arrival_p1 import (pd,np,FROZEN,catalog,CORNERS,batch,Path)
out=Path('shape_output')
out.mkdir(exist_ok=True)
@njit
def run_vertex(row,v,ssource,dsource,fa,sa,sdur,da,water,width,weights):
    cs,cd,cds,csd,surv,timing,support,dsupport,esd,eds,reverse,litter,cue,order,gate,attack,rho,conv,strength=row
    dfactor=np.exp(v*strength*(-(1.5-order)*cd+.8*support))
    dsfactor=np.exp(v*strength*.8*(dsupport-cds))
    sfactor=np.exp(-order*v*cs*strength)
    sdfactor=np.exp(-.8*v*csd*strength)
    failure=.1*np.exp(-.8*v*surv*strength)
    dend=da+60+5*v*timing

    def hazards(t,arrival,sz,dz,S,D,E):
        F=arrival<=t<arrival+45
        fs=.15+.02*max(t-arrival,0.)
        sf=.5 if gate else 1/(1+np.exp(-8*(sz-fs)))
        df=.5 if gate else 1/(1+np.exp(-3*(dz-.5*fs)))
        return (.5*.035*attack*sf*sfactor*(F and S),.5*.025*attack*df*dfactor*(F and D),
                .5*.06*attack*reverse*(E and t>=arrival+45),int(F))
    schedule=[]
    for step in range(2*water):
        t=step*.5
        S=sa<=t<sa+sdur; D=da<=t<dend; E=dend<=t<dend+5
        if not (S or D or E):continue
        sz=.15+.014*max(t-sa,0.); dz=.15+.015*max(t-da,0.)
        ds=.5 if gate else 1/(1+np.exp(-8*(dz-sz)))
        sg=.5 if gate else 1/(1+np.exp(-8*(sz-dz)))
        a=hazards(t,fa,sz,dz,S,D,E)
        b=hazards(t,fa+width/2,sz,dz,S,D,E)
        c=hazards(t,fa+width,sz,dz,S,D,E)
        h=hazards(t,fa+width/4,sz,dz,S,D,E)
        k=hazards(t,fa+3*width/4,sz,dz,S,D,E)
        if not ((a[3] or b[3] or c[3] or h[3] or k[3]) or (S and D) or E):continue
        schedule.append((a,b,c,h,k,.5*.025*attack*ds*dsfactor*eds*(S and D),
                         .5*.020*attack*sg*sdfactor*esd*(S and D),.5*failure*E,D))
    Bf=Bs=Bd=1.;prevf=prevs=0.;meanf=0.
    for year in range(80):
        x,y,z=Bf*weights[0],Bf*weights[1],Bf*weights[2]
        m,n=Bf*weights[3],Bf*weights[4]
        s,d=Bs,Bd
        for a,b,c,h,k,r,u,fail,D in schedule:
            sf=s/(1.+cue*d*D)
            df=d
            if litter:
                f=x*a[3]+y*b[3]+z*c[3]+m*h[3]+n*k[3]
                df*=((1-v)*2/(1+f)+v*2*f/(1+f*f))
            ds=r*d
            dh=u*s+a[2]*x+b[2]*y+c[2]*z+h[2]*m+k[2]*n+fail
            if a[3]:x*=np.exp(-a[0]*sf-a[1]*df)
            if b[3]:y*=np.exp(-b[0]*sf-b[1]*df)
            if c[3]:z*=np.exp(-c[0]*sf-c[1]*df)
            if h[3]:m*=np.exp(-h[0]*sf-h[1]*df)
            if k[3]:n*=np.exp(-k[0]*sf-k[1]*df)
            if ds:s*=np.exp(-ds)
            if dh:d*=np.exp(-dh)
        if year>=60:meanf+=Bf/20
        f=x+y+z+m+n
        assert fa+width+45<=water and sa+sdur<=water
        Bf=.4*Bf+rho*conv*.8*prevf/(1+prevf)+(1-rho)*.6
        Bs=.5*Bs+rho*conv*.8*prevs/(1+prevs)+(1-rho)*.5*ssource
        Bd=rho*conv*d/(1+d)+(1-rho)*dsource

        prevf,prevs=f,s
    return meanf

@njit(parallel=True)
def pulses(parameters,stages,corners,width,weights,offset):
    res=np.empty((len(parameters),8))
    for i in prange(len(parameters)):
        for j in range(8):
            v,s,d=corners[j]
            res[i,j]=run_vertex(parameters[i],v,s,d,20,stages[i,0],stages[i,1],20+offset,180,width,weights)
    return res

def main():
    saved=pd.read_csv(FROZEN/'P1_original4096_isolated_timing_duration_80year.csv.gz',dtype={'arm':str}).sort_values('draw_id')
    src=saved.merge(catalog(),on='model_id',validate='many_to_one',sort=False)
    assert len(src)==4096 and not src.behavior.eq('risk_refuge').any()
    src['cue']=np.where(src.behavior=='cue_SF',3.,0.)
    src['order']=src.refuge_order.map({'D':.25,'equal':.75,'S':1.25})
    cols='cover_SF cover_DF cover_DS cover_SD survival timing support_DF support_DS edge_SD edge_DS reverse litter cue order gate_code attack rho conversion strength'.split()
    pars=src[cols].to_numpy(float);assert np.isfinite(pars).all()
    stages=src[['s_arrival','S_duration']].to_numpy(int)
    reference=pd.read_csv(FROZEN/'P1_original32768_vegetation_predator_corners.csv.gz').sort_values(['draw_id','vertex'])

    take=src.arm.isin(['00','11']).to_numpy()
    sub=src.loc[take,['source_id','stage_design','arm']].copy()
    boot=np.random.default_rng(20261229).integers(256,size=(2000,256))

    pars,stages=pars[take],stages[take]
    corners=np.array(CORNERS)
    ref=reference['F_B'].to_numpy().reshape(len(src),8)[take]

    assert len(pars)==len(stages)==len(sub)==2048
    corners=np.array(CORNERS)
    rows=[]
    # Implementation order is early, median, late, first quartile, third quartile.
    for width in (26,46):
        for label,w in [('sync',(0.,1.,0.,0.,0.)),('three',(1/3,1/3,1/3,0.,0.)),('five',(.2,.2,.2,.2,.2)),('peaked',(.0625,.375,.0625,.25,.25)),('edges',(.5,0.,.5,0.,0.))]:
            a=pulses(pars,stages,corners,width,w,0)
            if label=='sync':
                expected=batch(pars,stages,corners,width/2,0,0,180)[:,:,0]
                np.testing.assert_allclose(a,expected,atol=1e-10,rtol=1e-10)
            sub['v']=np.log(a).mean(axis=1)
            z=sub.pivot(index=['stage_design','source_id'],columns='arm',values='v')
            for (stage,source),value in (z['11']-z['00']).items():
                rows.append((width,label,stage,source,value))
            print(width,label,flush=True)
    raw=pd.DataFrame(rows,columns=['width','profile','stage','source','net'])
    raw.to_csv(out/'paired.csv.gz',index=False)
    summary=[]
    for (width,stage),g in raw.groupby(['width','stage']):
        mat=g.pivot(index='source',columns='profile',values='net')
        b=mat['sync'].to_numpy()
        for label in mat:
            a=mat[label].to_numpy()
            trim=lambda x:np.sort(x)[26:-26].mean()
            kept=(abs(a*b)>1e-20)&(a*b>0)
            bounds=np.quantile(a[boot].mean(axis=1),[.025,.975])
            summary.append([width,stage,label,b.mean(),a.mean(),*bounds,np.median(a),trim(a),sum(b>1e-10),sum(a>1e-10),sum((a< -1e-10)&(b>1e-10)),sum((a>1e-10)&(b< -1e-10)),b[kept].mean(),a[kept].mean()])
    pd.DataFrame(summary,columns='width stage profile sync mean low high median trimmed positive_sync positive pos_neg neg_pos kept_sync kept_mean'.split()).to_csv(out/'shape.csv',index=False)
if __name__=='__main__':main()
