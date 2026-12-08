import numpy as np
from scipy.optimize import minimize_scalar
from model import CFG,MamdaniSystem

def fit_centers(train):
    """Покоординатная минимизация MAE, ограниченные шаги сохраняют порядок термов."""
    centers=np.array(CFG["centers"],dtype=float)
    target=train.expert_risk.to_numpy()
    def loss(params):
        return np.abs(MamdaniSystem(params).predict(train)-target).mean()
    best=loss(centers)
    for _ in range(3):
        start=best
        for i in range(len(centers)):
            def coordinate(value):
                proposal=centers.copy()
                proposal[i]=value
                return loss(proposal)
            result=minimize_scalar(coordinate,method="bounded",bounds=(.30,.70),options={"xatol":.005})
            if result.fun < best:
                centers[i]=result.x
                best=result.fun
        if start-best < .001:
            break
    return centers
