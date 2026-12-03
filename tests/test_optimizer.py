import itertools
import numpy as np
import pytest
from optimizer import optimize

P=[120,180,250]
A=np.array([[2,3,5],[1,2,2],[3,4,6]])
B=[160,100,240]

def test_against_enumeration():
    r=optimize(P,A,B)
    expected=max(np.dot(P,x) for x in itertools.product(range(81),range(54),range(33)) if np.all(A@x<=B))
    assert r['profit']==expected
    assert np.all(r['slack']>=0)

def test_zero_capacity():
    assert optimize(P,A,[0,0,0])['profit']==0

def test_demand():
    assert optimize(P,A,B,[1,2,3])['profit']==1230

def test_invalid():
    with pytest.raises(ValueError): optimize(P,A,[-1,2,3])
