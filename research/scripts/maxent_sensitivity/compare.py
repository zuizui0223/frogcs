"""Same-cohort comparison: original L2 logistic vs finite-background MaxEnt.
MaxEnt is directly optimized as log(mean_bg exp(F beta)) - mean_presence(F beta)
+ ||beta||²/(2 n_presence), with exactly the original LQ standardized features.
This is a mathematical MaxEnt implementation, not the maxnet/maxent.jar package.
"""
import hashlib, math, json, sys
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logsumexp
from scipy.optimize import minimize
from scipy.stats import rankdata,spearmanr
from sklearn.preprocessing import StandardScaler,FunctionTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits
S=Path(sys.argv[1] if len(sys.argv)>1 else '.poster/mapsrc'); O=Path(sys.argv[2] if len(sys.argv)>2 else '.poster/maxent/results'); O.mkdir(parents=True,exist_ok=True)
cols=['bio1','bio4','bio12','bio15','water']; terms=['O','S','V','O:S','O:V','S:V','O:S:V']
taxa=pd.read_csv(S/'training_presence_environment.csv.gz'); bg=pd.read_csv(S/'background.csv.gz'); site=pd.read_csv(S/'primary_site_landscape_context.csv.gz'); env=pd.read_csv(S/'naamp_site_environment.csv.gz').set_index('site').loc[site.site]; models=pd.read_json(S/'models.json'); models=models[(models.status=='fit')&(models.guild.eq('Odonata')|models.species.str.startswith(('Ambystoma ','Notophthalmus ')))]; assert len(models)==22 and len(site)==4248

def thin(t):
    t=t.sort_values('id').copy(); t['c1']=np.floor((t.lon+180)*6); t['c2']=np.floor((90-t.lat)*6)
    return t.drop_duplicates(['c1','c2'])
def fold(t,size):
    return np.array([int(hashlib.sha256(f'{math.floor(lon/size)},{math.floor(lat/size)}'.encode()).hexdigest()[:8],16)%5 for lon,lat in zip(t.lon,t.lat)])
def logistic(x,y):
    m=make_pipeline(StandardScaler(),FunctionTransformer(lambda z:np.column_stack([z,z*z])),StandardScaler(),LogisticRegression(C=1,class_weight='balanced',max_iter=2000)).fit(x,y)
    return m.decision_function

def maxent(x,y):
    s1=StandardScaler().fit(x); f=lambda a:np.column_stack([s1.transform(a),s1.transform(a)**2]); s2=StandardScaler().fit(f(x)); g=lambda a:s2.transform(f(a)); z=g(x); p=z[y==1].mean(0); b=z[y==0]; lam=1/int(y.sum())
    def obj(w):
        score=b@w; lse=logsumexp(score); wgt=np.exp(score-lse)
        return lse-np.log(len(b))-p@w+lam*(w@w)/2, b.T@wgt-p+lam*w
    m=minimize(obj,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':2000,'gtol':1e-9,'ftol':1e-14}); assert m.success, m.message
    assert np.max(np.abs(obj(m.x)[1]))<1e-5
    return lambda a:g(a)@m.x

def rank(x):
    x=rankdata(x);return (x-x.mean())/x.std()
def centered(a,r):
    a=np.asarray(a); shape=a.shape; a=a.reshape(len(r),-1); _,g=np.unique(r,return_inverse=True); n=np.bincount(g); means=np.column_stack([np.bincount(g,weights=a[:,i])/n for i in range(a.shape[1])]);return (a-means[g]).reshape(shape)
def fit(o,s,v,y,r,within):
    o,s,v,y=map(rank,[o,s,v,y]); d=np.column_stack([o,s,v,o*s,o*v,s*v,o*s*v]);
    if within:d=centered(d,r);y=centered(y,r)
    return np.linalg.lstsq(np.column_stack([np.ones(len(y)),d]),y,rcond=None)[0][1:]

def main():
    auc=[]; scores={}; species=[]; checks=[]
    for m in models.itertuples():
        p=taxa[taxa.species.eq(m.species)]; b=bg if m.background=='uniform' else thin(taxa[taxa.guild.eq(m.guild)&taxa.species.ne(m.species)]); assert (len(p),len(b))==(m.cells,m.background_cells),(m.species,len(p),len(b),m.cells,m.background_cells)
        xy=pd.concat([p,b],ignore_index=True); x=xy[cols].to_numpy(); y=np.r_[np.ones(len(p)),np.zeros(len(b))]
        for algo,alg in [('logistic',logistic),('maxent_lq',maxent)]:
            f=alg(x,y); values=np.searchsorted(np.sort(f(bg[cols].to_numpy())),f(env[cols].to_numpy()),side='right')/len(bg); scores[m.background,m.guild,algo,m.species]=values
            for size in (2,4):
                folds=fold(xy,size)
                for k in range(5):
                    t=folds==k; a=int(y[t].sum()); n=int(t.sum()-a); tr=~t; c=int(y[tr].sum()); d=int(tr.sum()-c)
                    if a<5 or n<20 or c<20 or d<20:continue
                    f2=alg(x[tr],y[tr]);auc.append([m.background,m.guild,m.species,algo,size,k,a,n,roc_auc_score(y[t],f2(x[t]))])
        sp=spearmanr(scores[m.background,m.guild,'logistic',m.species],scores[m.background,m.guild,'maxent_lq',m.species]).statistic;species.append([m.background,m.guild,m.species,sp]);print(m.background,m.species,round(sp,3),flush=True)
        # Replay archived original six-predictor scores before evaluating five-predictor alternatives.
        c=cols[:4]+['flooded','water']; f=logistic(xy[c].to_numpy(),y); scores[m.background,m.guild,'original6',m.species]=np.searchsorted(np.sort(f(bg[c].to_numpy())),f(env[c].to_numpy()),side='right')/len(bg)
    v=site.flooded_3000m_mean.to_numpy(); y=site.strong_rate.to_numpy(); r=site.route.to_numpy(); blocks=[np.flatnonzero(r==z) for z in sorted(set(r))];rng=np.random.default_rng(20261031);draws=[np.arange(len(r))]+[np.concatenate([blocks[k] for k in rng.integers(len(blocks),size=len(blocks))]) for _ in range(1000)]; results=[]; sitescores=pd.DataFrame({'site':site.site}); rankcorr=[]
    for b in ['uniform','target_group']:
        guilds={}
        for algo in ['original6','logistic','maxent_lq']:
            for g,key in [('Odonata','Odonata'),('Caudata','pond_breeding_Caudata')]:
                a=np.mean([x for (bb,gg,aa,sp),x in scores.items() if (bb,gg,aa)==(b,g,algo)],axis=0);guilds[algo,g]=a;sitescores[f'{b}_{algo}_{g}']=a
                if algo=='original6':
                    old=site[f'mean_suitability_{key}_{b}'].to_numpy(); diff=np.max(abs(old-a));checks.append([b,g,float(diff)]);assert diff<=.00025,(b,g,diff)
        for g in ('Odonata','Caudata'):rankcorr.append([b,g,spearmanr(guilds['logistic',g],guilds['maxent_lq',g]).statistic])
        ar={}
        for algo in ['logistic','maxent_lq']:
            o,s=guilds[algo,'Odonata'],guilds[algo,'Caudata']; ar[algo]=np.array([[fit(o[i],s[i],v[i],y[i],r[i],w) for w in [False,True]] for i in draws])
        for a,arr in [*ar.items(),('paired_difference',ar['maxent_lq']-ar['logistic'])]:
            for w in [0,1]:
                for j,t in enumerate(terms):
                    lo,hi=np.quantile(arr[1:,w,j],[.025,.975]);results.append([b,a,w,t,arr[0,w,j],lo,hi])
        print('boots complete',b,flush=True)
    pd.DataFrame(auc,columns=['background','guild','species','algorithm','block_degrees','fold','positive_test','background_test','auc']).to_csv(O/'auc_folds.csv',index=False)
    pd.DataFrame(results,columns=['background','algorithm','within_route','term','beta','lo','hi']).to_csv(O/'coefficients.csv',index=False)
    pd.DataFrame(species,columns=['background','guild','species','spearman']).to_csv(O/'species_rank_agreement.csv',index=False);pd.DataFrame(rankcorr,columns=['background','guild','spearman']).to_csv(O/'guild_rank_agreement.csv',index=False)
    sitescores.to_csv(O/'site_scores.csv.gz',index=False);(O/'audit.json').write_text(json.dumps({'replay_original6_max_abs':checks,'n_sites':len(site),'n_routes':len(blocks),'n_bootstraps':1000,'feature_columns':cols,'maxent':'finite background log-linear exponential family, fixed L2 lambda 1/n presence, same LQ features; not maxnet package','source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in S.glob('*.gz')}},indent=2))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
