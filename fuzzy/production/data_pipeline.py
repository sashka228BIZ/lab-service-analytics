import numpy as np
import pandas as pd

def generate(seed=42,n=1600):
    rng=np.random.default_rng(seed)
    pressure=rng.beta(2,2,n)
    def mix(lo,hi,reverse=False):
        z=.7*pressure+.3*rng.random(n)
        if reverse:
            z=1-z
        return lo+(hi-lo)*z
    utilization=np.clip(88+45*(pressure-.5)+rng.normal(0,10,n),40,120)
    df=pd.DataFrame(dict(utilization=utilization,defect_rate=mix(0,15),downtime_pct=mix(0,30),overdue_orders=np.rint(mix(0,40)).astype(int),staff_availability=mix(60,100,True),energy_overrun=mix(-10,30)))
    # Независимый синтетический эксперт оценивает брак, простои и дефицит персонала.
    reference=100*(.25*df.defect_rate/15+.22*df.downtime_pct/30+.16*df.overdue_orders/40+.16*(100-df.staff_availability)/40+.10*(df.energy_overrun+10)/40+.11*np.minimum(1,abs(df.utilization-85)/35))
    df["expert_risk"]=(reference+rng.normal(0,3,n)).clip(0,100)
    return df
