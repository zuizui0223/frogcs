import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
p=Path(__file__).parent
d=pd.read_csv(p/'formal_effects.csv')
fig,axs=plt.subplots(1,2,figsize=(7.4,3.3),sharey=True)
terms=['O:S','O:V','S:V','O:S:V']
for ax,bg,title in zip(axs,['uniform','target_group'],['(a) Uniform background','(b) Target-group background']):
 for model,off,col,marker,label in [('raw',.12,'#007d8a','o','Geographic'),('raw_route',-.12,'#334d91','s','Within route')]:
  a=d[(d.background==bg)&(d.model==model)].set_index('term').loc[terms]
  y=[3-i+off for i in range(4)]
  ax.errorbar(a.beta,y,xerr=[a.beta-a.lo,a.hi-a.beta],fmt=marker,color=col,capsize=3,lw=1.7,ms=5,label=label)
 ax.axvline(0,c='#777777',ls='--',lw=.9);ax.set_xlim(-.32,.16);ax.set_xticks([-.3,-.2,-.1,0,.1]);ax.set_yticks([3,2,1,0],['O × S','O × V','S × V','O × S × V']);ax.set_title(title,loc='left',fontsize=10);ax.grid(axis='x',alpha=.13);ax.spines[['top','right','left']].set_visible(False);ax.tick_params(axis='y',length=0)
axs[0].legend(loc='lower left',bbox_to_anchor=(0,-.34),ncol=2,frameon=False,fontsize=9)
fig.supxlabel('Interaction coefficient (standardized ranks)',y=.085,fontsize=10)
fig.subplots_adjust(left=.15,right=.98,wspace=.18,bottom=.25,top=.88)
fig.savefig(p/'Figure1_Primary_Acoustic_Interactions.png',dpi=300,bbox_inches='tight')
