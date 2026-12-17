"""Regenerate figures from released aggregate tables only."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures'; OUT.mkdir(exist_ok=True)
NAVY='#193c59'; TEAL='#187e80'; RED='#b04d43'; GREY='#9daab3'; GOLD='#c79747'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#253746','axes.titleweight':'bold','axes.grid':True,'grid.alpha':.20,'axes.axisbelow':True,'svg.fonttype':'none','savefig.bbox':'tight','savefig.dpi':160})
def read(n):return pd.read_csv(ROOT/'results'/n)
def plot(title,ylabel=None,figsize=(7.5,3.8)):
 f,a=plt.subplots(figsize=figsize);a.set_title(title,loc='left',pad=10);a.set_ylabel(ylabel or '');return f,a
def save(f,n):
 f.tight_layout();f.savefig(OUT/(n+'.svg'));f.savefig(OUT/(n+'.pdf'));plt.close(f)
def short(d):return [str(x)[-2:]+' Nov' for x in d]

def main():
 q=read('order_ablation_daily.csv').query("phase=='NOV_USED_HOLDOUT' and algorithm=='BOOST' and group=='ALL'")
 f,axes=plt.subplots(1,2,figsize=(9,3.8),sharex=True)
 for a,t,title in zip(axes,['any_fill','withdrawal_proxy'],['Individual fill','Withdrawal proxy']):
  g=q[q.target==t].groupby('model').log_loss.mean();a.plot(range(len(g)),g.values,'o-',color=NAVY);a.set_xticks(range(len(g)),['Base','Order','Time','Queue','Age','Full'],rotation=30,ha='right');a.set_title(title,loc='left');a.set_ylabel('Equal-day log loss')
 save(f,'feature_ablation')
 age=read('age_placebo_daily.csv'); f,a=plot('Age permutation: test-input sensitivity','Log-loss reduction vs queue (%)')
 x=np.arange(len(age));a.axhline(0,color=NAVY,lw=.8);a.bar(x-.19,age.original_age_gain_pct,.38,label='Original age',color=TEAL);a.bar(x+.19,age.placebo_age_gain_pct,.38,label='Permuted age',color=GREY);a.set_xticks(x,short(age.date),rotation=30,ha='right');a.legend(frameon=False);save(f,'age_permutation')
 s=read('age_strata.csv').query("model=='M4_AGE'").set_index('group').loc[['AGE_0_0.1s','AGE_0.1_0.5s','AGE_0.5_1s','AGE_1_5s','AGE_5_30s','AGE_30_infs']]; f,a=plot('Withdrawal proxy by sampled order age','Equal-day event frequency (%)');a.bar(range(6),100*s.actual_rate,color=TEAL);a.set_xticks(range(6),['<0.1','0.1–0.5','0.5–1','1–5','5–30','≥30']);a.set_xlabel('Order age (seconds); length-biased sampling, not hazards');a.set_ylim(0,100);save(f,'withdrawal_by_age')
 au=read('fifo_audit.csv'); vals=[au.trade_events.sum(),au.eligible_events.sum(),au.contested_events.sum(),au.conditional_events.sum()];f,a=plot('FIFO audit: event denominators',figsize=(7.5,3.4));a.barh(range(4),np.array(vals)/1e6,color=[GREY,NAVY,NAVY,TEAL]);a.set_yticks(range(4),['Trade events','Eligible events','Contested events','Conditional subset']);a.invert_yaxis();a.set_xlabel('Events (millions)');a.set_xlim(0,6.1)
 for i,v in enumerate(vals):a.text(v/1e6+.06,i,f'{v:,}',va='center')
 save(f,'fifo_validation')
 d=read('depth_development.csv').query("horizon==1 and group=='ROLLING_P95'").set_index('model'); j=read('depth_joint_daily.csv'); vals=[d.loc[m,'crps'] for m in ['M0_PERSISTENCE','M1_EMPIRICAL','M2_AGG','M3_LEVEL3']]+[j[m].mean() for m in ['DIRECT_AGG','JOINT_AGG','JOINT_LEVEL3']];f,a=plot('One-second depth forecasting | October development','',figsize=(7.5,4.0));a.barh(range(7),vals,color=[GREY,NAVY,NAVY,TEAL,NAVY,NAVY,TEAL]);a.set_yticks(range(7),['Persistence','Empirical','Aggregate GBM','L3 GBM','Direct forest','Joint aggregate','Joint L3']);a.invert_yaxis();a.set_xlabel('CRPS (lower is better)');a.set_xlim(0,3.9)
 for i,v in enumerate(vals):a.text(v+.04,i,f'{v:.3f}',va='center')
 save(f,'liquidity_forecasting')
 d=read('depth_confirmation_daily.csv').query("group=='ABS_10' and component=='RETAINED'");p=d.pivot(index='date',columns='model',values='crps'); v=100*(p.JOINT_AGG-p.JOINT_LEVEL3)/p.JOINT_AGG; b=read('reaction_confirmation_daily.csv').query("group=='ROLLING_P95'").pivot(index='date',columns='model',values='conditional_breakout_logloss');w=100*(b.B0_NULL-b.B6_L3_L3_FORECAST)/b.B0_NULL; f,axs=plt.subplots(2,1,figsize=(8,5.6),sharex=True)
 for a,y,title in zip(axs,[v,w],['Retained depth ≥10 contracts (CRPS)','Conditional breakout (log loss)']):
  a.bar(range(10),y,color=[TEAL if t>=0 else RED for t in y]);a.axhline(0,color=NAVY,lw=.8);a.set_title(title,loc='left');a.set_ylabel('Reduction (%)')
 axs[0].axhline(2,color=GOLD,ls='--',label='Daily threshold');axs[0].legend(frameon=False);axs[-1].set_xticks(range(10),short(p.index),rotation=30,ha='right');save(f,'november_validation')
 l=read('latency.csv');f,a=plot('Observed timing of relative-wall contacts and reactions','Already occurred / resolved (%)');a.plot(l.latency_ms,l.contact_already_occurred_pct,'o-',label='Contact',color=NAVY);a.plot(l.latency_ms,l.reaction_already_resolved_pct,'s-',label='Reaction',color=TEAL);a.set_xscale('log');a.set_xlabel('Delay after initial observation (ms)');a.set_ylim(0,100);a.legend(frameon=False);save(f,'execution_latency')
 ex=read('execution_totals.csv').pivot(index='policy',columns='method',values='total_net').loc[['CANCEL_250MS','CANCEL_1S','LEAVE_5S','SPREAD_2T_CANCEL_1S']];f,a=plot('Stylized passive execution | five October days','Net P&L (USD)');x=np.arange(4)
 for i,m in enumerate(['TOUCH','QUEUE_WITNESS','THROUGH']):a.bar(x+(i-1)*.24,ex[m],.24,label=m.replace('_',' ').title(),color=[GREY,TEAL,NAVY][i])
 a.set_xticks(x,['Cancel 250 ms','Cancel 1 s','Leave 5 s','Spread filter'],rotation=15,ha='right');a.legend(frameon=False);save(f,'execution_performance')
 pit=read('depth_pit.csv').query("horizon==1 and group=='ROLLING_P95' and model in ['M2_AGG','M3_LEVEL3']");f,a=plot('Randomized PIT | October depth forecasts','Fraction');
 for m,col in [('M2_AGG',NAVY),('M3_LEVEL3',TEAL)]:
  p=pit[pit.model==m];a.plot(p.bin,p.fraction,'o-',color=col,label=m)
 a.axhline(.1,ls='--',color=GREY);a.set_xlabel('PIT bin');a.legend(frameon=False);save(f,'forecast_calibration')
 # Compare daily improvements within metric-specific panels, without treating them as one information measure.
 def points(frame,metric,base,challenger):
  p=frame.pivot(index='date',columns='model',values=metric)
  v=100*(p[base]-p[challenger])/p[base]
  return v.to_numpy(),100*(p[base].mean()-p[challenger].mean())/p[base].mean()
 wall=read('frozen_wall_order_daily.csv').query("family=='wall' and target=='any_initial_fill'")
 order=read('order_ablation_daily.csv').query("phase=='NOV_USED_HOLDOUT' and algorithm=='BOOST' and group=='ALL'")
 depth=read('depth_confirmation_daily.csv'); reaction=read('reaction_confirmation_daily.csv').query("group=='ROLLING_P95'")
 panels=[('Order outcomes | log loss', [('Wall fill: BASE to L3 (F1)',*points(wall,'log_loss','BASE','LEVEL3')),('Individual fill: TIME to FULL (R)',*points(order.query("target=='any_fill'"),'log_loss','M2_TIME','M5_FULL')),('Withdrawal: TIME to FULL (R)',*points(order.query("target=='withdrawal_proxy'"),'log_loss','M2_TIME','M5_FULL'))]),('Depth | CRPS', [('Relative walls: total (F2)',*points(depth.query("group=='ROLLING_P95' and component=='TOTAL'"),'crps','JOINT_AGG','JOINT_LEVEL3')),('Depth ≥10: retained (F2)',*points(depth.query("group=='ABS_10' and component=='RETAINED'"),'crps','JOINT_AGG','JOINT_LEVEL3'))]),('Reaction | log loss', [('Conditional breakout: B0 to B6 (F2)',*points(reaction,'conditional_breakout_logloss','B0_NULL','B6_L3_L3_FORECAST'))])]
 f,axes=plt.subplots(3,1,figsize=(9,5.3),gridspec_kw={'height_ratios':[3,2,1]})
 for a,(title,rows) in zip(axes,panels):
  a.axvline(0,color=NAVY,lw=.8);a.set_title(title,loc='left',fontsize=11)
  for i,(label,v,avg) in enumerate(rows):
   a.scatter(v,i+np.linspace(-.12,.12,len(v)),color=GREY,s=21,alpha=.9,zorder=3)
   a.scatter(avg,i,marker='D',color=TEAL,s=46,zorder=4,edgecolor='white',linewidth=.5)
  a.set_yticks(range(len(rows)),[x[0] for x in rows]);a.set_ylim(len(rows)-.6,-.4);a.grid(axis='y',visible=False)
  a.set_xlabel('Relative loss reduction (%)',fontsize=9)
 f.suptitle('Predictive gains across tasks | November evaluations',x=.02,ha='left',weight='bold',fontsize=13)
 f.text(.02,.012,'Grey: daily reductions; teal diamond: equal-day mean loss reduction. Different baselines and losses.',fontsize=9)
 f.tight_layout(rect=(0,.04,1,.95));save(f,'research_overview')
if __name__=='__main__':main()
