"""Main geographic-only Figure 1 and Japanese conference poster panel."""
import json, argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.lines import Line2D

p=Path(__file__).parent
d=pd.read_csv(p/'formal_effects.csv')
cur=pd.read_csv(p/'geographic_prediction_curves.csv')
meta=json.loads((p/'geographic_prediction_receipt.json').read_text())
args=argparse.ArgumentParser();args.add_argument('--poster',action='store_true');poster=args.parse_args().poster
if poster:
    plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7})
    fig,axs=plt.subplots(1,3,figsize=(11.8,1.32),gridspec_kw={'width_ratios':[1.15,1,1]})
    fig.subplots_adjust(left=.105,right=.992,top=.69,bottom=.25,wspace=.48)
else:
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7})
    fig,axs=plt.subplots(1,3,figsize=(8.15,3.0),gridspec_kw={'width_ratios':[1.08,1,1]})
    fig.subplots_adjust(left=.115,right=.985,top=.83,bottom=.24,wspace=.54)
colors={'zero':'#53697b','positive_median':'#007e69'}
terms=['O:S','O:V','S:V','O:S:V']; a=d[(d.background=='uniform')&(d.model=='raw')].set_index('term').loc[terms]
ax=axs[0];ys=np.arange(3,-1,-1)
ax.errorbar(a.beta,ys,xerr=[a.beta-a.lo,a.hi-a.beta],fmt='o',color='#007d8a',capsize=2.6,lw=1.5,ms=4.5,zorder=3)
ax.axvline(0,c='#77848d',ls='--',lw=.7);ax.set_xlim(-.32,.16);ax.set_ylim(-.5,3.5)
ax.set_xticks([-.3,-.15,0,.15]);ax.set_yticks(ys,['トンボ×有尾類','トンボ×植生','有尾類×植生','三者交互作用'] if poster else ['O × S','O × V','S × V','O × S × V'])
ax.set_xlabel('交互作用の係数（標準化順位）' if poster else 'Interaction coefficient')
ax.set_title('A  4つの交互作用（95%区間）' if poster else 'a  Geographic interactions',loc='left',fontsize=8.5 if poster else 9,fontweight='bold',pad=4)
ax.grid(axis='x',alpha=.14)
if poster:
    ax.set_xlim(-.32,.23)
    for yy,vv in zip(ys,a.beta):ax.text(.22,yy,f'{vv:+.3f}',ha='right',va='center',fontsize=7,color='#006c78',fontweight='bold')
for i,(guild,name) in enumerate([('Odonata','トンボ'),('Caudata','有尾類')],start=1):
    ax=axs[i]
    for level in ['zero','positive_median']:
        b=cur[(cur.guild==guild)&(cur.vegetation==level)]
        x=b.suitability_rank.to_numpy();y=b.estimate.to_numpy()
        ax.fill_between(x,b.lo.to_numpy(),b.hi.to_numpy(),color=colors[level],alpha=.16,linewidth=0)
        ax.plot(x,y,color=colors[level],lw=1.7,ls='--' if level=='zero' else '-',zorder=3)
    ax.axhline(0,color='#80919b',alpha=.45,lw=.6)
    ax.set_xlim(*meta['range']);ax.set_ylim(-.34,1.02);ax.set_yticks([-.25,0,.5,1]);ax.set_xticks([-1,0,.5])
    ax.set_xlabel(name+'の適合度（標準化順位）' if poster else guild+' suitability (rank z)')
    if i==1:ax.set_ylabel('強い鳴き声の予測順位' if poster else 'Predicted strong calling (rank z)')
    elif poster:ax.tick_params(labelleft=False)
    ax.set_title(('B  トンボ：足場仮説へ' if i==1 else 'C  有尾類：隠れ場仮説へ') if poster else ('b  Odonate suitability' if i==1 else 'c  Caudate suitability'),loc='left',fontsize=8.5 if poster else 9,fontweight='bold',pad=4)
    ax.grid(axis='y',alpha=.13)
for ax in axs:
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#78919a')
    ax.tick_params(length=2,pad=2)
# Same fitted values and bands in both outputs.
high=meta['vegetation_positive_median_observed']
handles=[Line2D([0],[0],color=colors['zero'],ls='--',lw=1.7,label='冠水植生なし（0%）' if poster else 'Flooded vegetation 0%'),Line2D([0],[0],color=colors['positive_median'],lw=1.7,label=f'冠水植生あり（{high:.2f}%）' if poster else f'Flooded vegetation {high:.2f}%')]
if poster:
    # Shared legend above the two curves, separated from panel headings.
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.72,1.02),ncol=2,frameon=False,fontsize=7.5,handlelength=2,columnspacing=1.4)
    fig.patch.set_alpha(0)
    for ax in axs:ax.patch.set_alpha(0)
    fig.savefig(p/'poster_geographic_interactions.png',dpi=400,transparent=True)
else:
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.68,.99),ncol=2,frameon=False,fontsize=7,handlelength=2)
    fig.savefig(p/'Figure1_Primary_Acoustic_Interactions.png',dpi=300,facecolor='white')
