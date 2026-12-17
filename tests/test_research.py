from collections import Counter
import numpy as np
import pandas as pd
import pytest
from blv import priority, refresh, contact, sampled_labels, scoring, diagnostics
from blv.audit import audited_class
from blv.decomposition import prepare
from blv.synthetic import example_stream
from blv.inference import exact_signflip, paired_comparison

@pytest.mark.parametrize("check", [priority.test_queue, refresh.test_refresh, contact.test_labels, sampled_labels.test_labels, scoring.test_scoring, diagnostics.test_permutation])
def test_original_checks(check):
    check()


def test_audit_refresh():
    stats, diag = Counter(), Counter()
    q = audited_class(stats, diag, [], 0, 1000)()
    messages = example_stream()
    for m in messages[:-1]:
        m.apply_to(q)
    assert list(q.queues[("B",100)]) == [1,2]
    messages[-1].apply_to(q)
    assert list(q.queues[("B",100)]) == [2,1]
    assert q.book.bbo() == (100,100.25,5,4,2,1)
    assert stats['contested_exact'] == 1
    assert diag['no_cancel_exact'] == 1

@pytest.mark.parametrize('seed', range(12))
def test_queue_invariants(seed):
    rng=np.random.default_rng(seed)
    q=priority.QueueBook()
    for i in range(1,101):
        if q.book.orders and rng.random()<.5:
            oid=int(rng.choice(list(q.book.orders)))
            side,price,size=q.book.orders[oid]
            if rng.random()<.5:
                q.apply('C',side,price,int(rng.integers(1,size+1)),oid,0,i)
            else:
                q.apply('M',side,price,int(rng.integers(1,10)),oid,0,i)
        else:
            q.apply('A','B',float(rng.choice([99,100])),int(rng.integers(1,10)),i,0,i)
        for key, orders in q.queues.items():
            assert [q.priority[o][0] for o in orders] == sorted(q.priority[o][0] for o in orders)
            features=q.level_features(key,i)
            assert len(features)==len(orders)
            assert sum(q.book.orders[o][2] for o in orders)==q.book.levels(key[0])[key[1]][0]

@pytest.mark.parametrize('seed',range(8))
def test_crps_direct(seed):
    rng=np.random.default_rng(seed)
    x=np.sort(rng.integers(0,30,(9,16)),axis=1); y=rng.integers(0,30,9)
    expected=np.abs(x-y[:,None]).mean(axis=1)-.5*np.abs(x[:,:,None]-x[:,None,:]).mean(axis=(1,2))
    np.testing.assert_allclose(scoring.crps_empirical(x,y),expected,atol=1e-12)


def test_decomposition():
    d=prepare(pd.DataFrame({'depth_t':[10,0,5],'depth_1s':[8,2,0],'retained_initial_1s':[6,0,0]}))
    assert d.N.tolist()==[2,2,0]
    np.testing.assert_allclose(d.retention_fraction,[.6,0,0])


def test_inference():
    assert exact_signflip(np.ones(10))==2/1024
    assert exact_signflip(np.zeros(10))==1
    assert paired_comparison(np.ones(10),np.full(10,.97),daily_threshold=2)['passed']
    assert not paired_comparison(np.ones(10),np.full(10,.982),daily_threshold=2)['passed']


def test_quantiles():
    np.testing.assert_array_equal(scoring.rearrange_depth_quantiles([[3.2,-2,1.9]]),[[0,2,3]])
    assert scoring.binary_scores([1,0],[.5,.5])['brier']==.25
