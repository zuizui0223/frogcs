"""Compare synchronized and staggered entry around a common timing center."""
from entry_pulses import np,pd,FROZEN,catalog,CORNERS,batch,out,pulses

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
    rows=[]
    checks=[]
    plans={'even':(1/3,1/3,1/3),'center':(.1,.8,.1),'late':(.1,.1,.8),'early':(.8,.1,.1)}
    for offset in (0,-10,20):
        for width in ([2,4,21,26,45,46,104] if offset==0 else [46]):
            for label,w in plans.items():
                if width!=46 and label!='even':continue
                split=pulses(pars,stages,corners,width,w,offset)
                mean=width*(w[1]*.5+w[2])
                # Half-day kernel. Use nearest half-day also for the comparison schedule.
                midpoint=round(mean*2)/2
                synced=batch(pars,stages,corners,midpoint,0,offset,180)[:,:,0]
                def net(data):
                    sub['value']=np.log(data).mean(axis=1)
                    tab=sub.pivot(index=['stage_design','source_id'],columns='arm',values='value')
                    return (tab['11']-tab['00']).unstack()
                mixed=net(split)
                one=net(synced)
                for stage,row in mixed.iterrows():
                    x=row.to_numpy()
                    b=one.loc[stage].to_numpy()
                    ci=lambda a:np.quantile(a[boot].mean(axis=1),[.025,.975])
                    rows.append([offset,width,label,stage,mean,midpoint,b.mean(),*ci(b),x.mean(),*ci(x),(x-b).mean(),*ci(x-b),sum((b*x<0)&(np.abs(b)>1e-10)&(np.abs(x)>1e-10))])
                print(offset,width,label,flush=True)
    pd.DataFrame(rows,columns='odonate_shift width profile stage nominal_mean synchronized_day synchronized lower_s upper_s staggered lower_m upper_m difference lower_d upper_d flips'.split()).to_csv(out/'matched.csv',index=False)
if __name__=='__main__': main()
