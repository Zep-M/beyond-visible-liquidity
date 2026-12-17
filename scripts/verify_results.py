"""Recompute selected headline claims, not all manuscript numbers."""
from pathlib import Path
import json, sys
import pandas as pd
import numpy as np
from blv.inference import paired_comparison, exact_signflip
ROOT = Path(__file__).resolve().parents[1]

def read(name): return pd.read_csv(ROOT / 'results' / name)
def pair(d, column, a, b):
    p=d.pivot(index='date',columns='model',values=column)
    assert len(p)==10 and not p[[a,b]].isna().any().any()
    return p[a].to_numpy(),p[b].to_numpy()
def compute():
    audit=read('fifo_audit.csv')
    w=read('frozen_wall_order_daily.csv').query("family=='wall' and target=='any_initial_fill'")
    a,b=pair(w,'log_loss','BASE','LEVEL3')
    d=read('depth_confirmation_daily.csv').query("group=='ABS_10' and component=='RETAINED'")
    c,e=pair(d,'crps','JOINT_AGG','JOINT_LEVEL3')
    f=read('reaction_confirmation_daily.csv').query("group=='ROLLING_P95'")
    g,h=pair(f,'conditional_breakout_logloss','B0_NULL','B6_L3_L3_FORECAST')
    age=read('age_placebo_daily.csv')
    return {'order_observations':int(audit.order_observations.sum()),'november_records':int(read('november_reconstruction.csv').records.sum()),'original_fifo_agreement_pct':float(100*audit.contested_match.mean()),'conditional_fifo_agreement_pct':float(100*audit.conditional_match.mean()),'conditional_coverage_pct':float(100*audit.conditional_coverage.mean()),'original_pass_days':int(audit.original_pass.sum()),'conditional_pass_days':int(audit.conditional_pass.sum()),'wall_fill_gain_pct':float(100*(a.mean()-b.mean())/a.mean()),'wall_fill_signflip':exact_signflip(a-b),'age_gain_pct':float(100*(age.M3_QUEUE.mean()-age.M4_AGE.mean())/age.M3_QUEUE.mean()),'age_placebo_gain_pct':float(100*(age.M3_QUEUE.mean()-age.PLACEBO_MEAN.mean())/age.M3_QUEUE.mean()),'age_signflip':exact_signflip(age.M3_QUEUE-age.M4_AGE),'depth_confirmation':paired_comparison(c,e,daily_threshold=2),'depth_signflip':exact_signflip(c-e),'breakout_confirmation':paired_comparison(g,h),'breakout_signflip':exact_signflip(g-h),'abs10_observations':int(d.query("model=='JOINT_AGG'").observations.sum()),'relative_wall_observations':int(f.query("model=='B0_NULL'").observations.sum()),'relative_wall_contacts':int(f.query("model=='B0_NULL'").contacts.sum())}

if __name__=='__main__':
    actual=compute()
    if '--write' in sys.argv:
        (ROOT/'results/claims.json').write_text(json.dumps(actual,indent=2)+'\n')
    else:
        expected=json.loads((ROOT/'results/claims.json').read_text())
        def check(a,b):
            if isinstance(b,dict):
                assert a.keys()==b.keys()
                for k in b:check(a[k],b[k])
            elif isinstance(b,bool): assert a==b
            else: np.testing.assert_allclose(a,b,rtol=1e-10,atol=1e-12)
        check(actual,expected)
        print('Headline claims reproduced from aggregate tables.')
