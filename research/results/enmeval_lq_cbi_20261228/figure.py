"""Draw the main uniform-background forest plot from the frozen coefficients."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
p = Path(__file__).parent
d = pd.read_csv(p/'formal_effects.csv')
terms = ['O:S','O:V','S:V','O:S:V']
fig, ax = plt.subplots(figsize=(5.5,3.5))
for model,off,col,marker,label in [('raw',.12,'#007d8a','o','Geographic'),('raw_route',-.12,'#334d91','s','Within route')]:
    a = d[(d.background=='uniform') & (d.model==model)].set_index('term').loc[terms]
    assert len(a)==4
    y = [3-i+off for i in range(4)]
    ax.errorbar(a.beta, y, xerr=[a.beta-a.lo,a.hi-a.beta],fmt=marker,color=col,capsize=3,lw=1.7,ms=5,label=label)
ax.axvline(0,c='#777777',ls='--',lw=.9)
ax.set_xlim(-.32,.16); ax.set_ylim(-.5,3.5)
ax.set_xticks([-.3,-.2,-.1,0,.1])
ax.set_yticks([3,2,1,0],['O × S','O × V','S × V','O × S × V'])
ax.set_title('Uniform background',loc='left',fontsize=11)
ax.grid(axis='x',alpha=.13)
ax.spines[['top','right','left']].set_visible(False)
ax.tick_params(axis='y',length=0)
ax.set_xlabel('Interaction coefficient (standardized ranks)',fontsize=10)
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.24),ncol=2,frameon=False,fontsize=9)
fig.subplots_adjust(left=.23,right=.98,bottom=.29,top=.88)
fig.savefig(p/'Figure1_Primary_Acoustic_Interactions.png',dpi=300,bbox_inches='tight',facecolor='white')
