"""Evaluate the original P1 kernel over day offsets from the baseline arrival."""
from frog_arrival_p1 import (pd,np,FROZEN,catalog,CORNERS,batch,Path)
out=Path('entry_output')
out.mkdir(exist_ok=True)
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
    rows=[]
    effects=[]
    for day in sorted(set(range(0,61))|{65,70,75,80,85,90,95,100,105,110,115,120,125,130}):
        if day==0:
            data=batch(pars,stages,np.array(CORNERS),0,0,0,180)
            ref=reference[['F_B','audit_H_SF','audit_H_DF']].to_numpy().reshape(data.shape)
            np.testing.assert_allclose(data,ref,atol=1e-10,rtol=1e-10)
            print("P1 baseline max error",abs(data-ref).max(),flush=True)
            data=data[take]
        else:
            data=batch(pars[take],stages[take],np.array(CORNERS),day,0,0,180)
        sub['value']=np.log(data[:,:,0]).mean(axis=1)
        z=sub.pivot(index=['stage_design','source_id'],columns='arm',values='value')
        diff=(z['11']-z['00']).unstack('source_id')
        if day==0: base=diff.copy()
        assert diff.shape==(4,256)
        effects.append(diff.stack().rename('effect').reset_index().assign(delay=day))
        for stage,row in diff.iterrows():
            x=row.to_numpy()
            lo,hi=np.quantile(x[boot].mean(axis=1),[.025,.975])
            b=base.loc[stage].to_numpy()
            rows.append([day,stage,x.mean(),lo,hi,sum(x>1e-10),sum(x< -1e-10),sum((x*b<0)&(abs(x)>1e-10)&(abs(b)>1e-10))])
        print(day,diff.mean(axis=1).round(5).to_dict(),flush=True)
    df=pd.DataFrame(rows,columns='delay stage mean low high positive negative reversed'.split())
    df.to_csv(out/'grid.csv',index=False)
    pd.concat(effects).to_csv(out/'effects.csv.gz',index=False)
    print(df[df.delay.isin([0,20,40])].to_string(index=False))
    assert abs(df.query("delay==40 and stage=='LL'")['mean'].iloc[0]-.04221163943889)<1e-9
if __name__=='__main__': main()
