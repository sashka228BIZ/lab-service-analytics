import json
from pathlib import Path
import numpy as np
import skfuzzy as fuzz

ROOT=Path(__file__).parent
CFG=json.loads((ROOT/"config.json").read_text(encoding="utf8"))
NAMES=list(CFG["ranges"])
GRID=np.linspace(0,100,201)
SETS=np.array([(fuzz.trimf if len(p)==3 else fuzz.trapmf)(GRID,p) for p in CFG["outputs"]])

class Membership:
    def __init__(self,centers):
        self.centers=centers

    def degrees(self,inputs):
        values={}
        for i,k in enumerate(NAMES):
            lo,hi=CFG["ranges"][k]
            x=np.atleast_1d(np.asarray(inputs[k],dtype=float))
            if not np.all(np.isfinite(x)&(x>=lo)&(x<=hi)):
                raise ValueError(f"{k}: допустимо от {lo} до {hi}")
            if k=="overdue_orders" and np.any(x!=np.floor(x)):
                raise ValueError("Число просроченных заказов должно быть целым")
            x=(x-lo)/(hi-lo)
            c=self.centers[i]
            shapes=[fuzz.trapmf(x,[0,0,.12,c]),fuzz.trimf(x,[.12,c,.88]),fuzz.trapmf(x,[c,.88,1,1])]
            values.update({f"{k}:{j}":v for j,v in enumerate(shapes)})
        return values

class FuzzySystem:
    def __init__(self,centers=None):
        self.membership=Membership(CFG["centers"] if centers is None else centers)

    def activations(self,inputs):
        terms=self.membership.degrees(inputs)
        return np.array([(np.minimum if rule["op"]=="and" else np.maximum).reduce([terms[k] for k in rule["conditions"]]) for rule in CFG["rules"]])

    def classify(self,score):
        return CFG["categories"][int(np.argmax([np.interp(score,GRID,s) for s in SETS]))]

    def explain(self,inputs):
        degrees=self.activations(inputs)[:,0]
        return [(CFG["rules"][i],round(float(degrees[i]),3)) for i in np.argsort(-degrees)[:5] if degrees[i]>0]

    def predict(self,inputs):
        raise NotImplementedError

class MamdaniSystem(FuzzySystem):
    def predict(self,inputs):
        active=self.activations(inputs)
        levels=np.array([r["level"] for r in CFG["rules"]])
        strengths=np.stack([active[levels==level].max(axis=0) for level in range(4)])
        shape=np.minimum(strengths[:,:,None],SETS[:,None,:]).max(axis=0)
        # Точный центр тяжести кусочно-линейного контура на расчётной сетке.
        left,right=shape[:,:-1],shape[:,1:]
        width=np.diff(GRID)
        areas=(left+right)*width/2
        moments=areas*GRID[:-1]+width**2*(left+2*right)/6
        return moments.sum(axis=1)/areas.sum(axis=1)

class SugenoSystem(FuzzySystem):
    def predict(self,inputs):
        weights=self.activations(inputs)
        vals=np.array([CFG["singletons"][r["level"]] for r in CFG["rules"]])
        return (weights.T@vals)/weights.sum(axis=0)

def fitted():
    path=ROOT/"results"/"parameters.json"
    centers=json.loads(path.read_text()) if path.exists() else CFG["centers"]
    return MamdaniSystem(centers),SugenoSystem(centers)
