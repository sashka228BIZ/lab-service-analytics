import numpy as np
import pytest
from data_pipeline import generate
from model import CFG,NAMES,MamdaniSystem,SugenoSystem

def case(values):
    return dict(zip(NAMES,values,strict=True))

def test_reproducibility():
    assert generate(12).equals(generate(12))

@pytest.mark.parametrize("i",[0,1])
def test_limits(i):
    row={k:v[i] for k,v in CFG["ranges"].items()}
    assert np.isfinite(MamdaniSystem().predict(row)).all()

def test_overlap():
    row=case([85,4.65,5,5,93,0])
    terms=MamdaniSystem().membership.degrees(row)
    assert terms["defect_rate:0"][0]==pytest.approx(terms["defect_rate:1"][0])

@pytest.mark.parametrize("bad",[np.nan,np.inf,-1,41,2.4])
def test_invalid(bad):
    with pytest.raises(ValueError):
        MamdaniSystem().predict(case([85,2,1,bad,95,0]))

def test_scenarios():
    model=MamdaniSystem()
    values=[model.predict(case(row))[0] for row in ([80,0,0,0,100,-10],[90,7,15,20,80,10],[120,15,30,40,60,30])]
    assert values[0]<values[1]<values[2]
    assert values[2]-values[0]>35

def test_sugeno_reference():
    # Номинальная загрузка и идеальные остальные показатели: R01,R02,R03 дают один и тот же вывод 12.
    assert SugenoSystem().predict(case([80,0,0,0,100,-10]))[0]==pytest.approx(12)
