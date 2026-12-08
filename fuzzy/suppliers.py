"""Нечёткая оценка по примеру преподавателя от 30 сентября."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import skfuzzy as fuzz
SPECS={
    "delivery_delay":([0,30],[[0,0,7],[4,12,20],[15,25,30]]),
    "quality_defects":([0,20],[[0,0,4],[2,7,12],[10,16,20]]),
    "completeness":([70,100],[[70,70,82],[78,88,96],[92,98,100]]),
    "price_deviation":([-15,15],[[-15,0,5],[0,5,10],[7,12,15]]),
    "payment_delay":([0,60],[[0,0,10],[5,20,35],[30,50,60]])}
OUT=Path(__file__).parent/"results"/"suppliers"

def reliability_index(*values):
    degrees=[]
    for (name,(bounds,triangles)),v in zip(SPECS.items(),values,strict=True):
        if not bounds[0]<=v<=bounds[1]: raise ValueError(f"{name}: диапазон {bounds}")
        degrees.append([fuzz.trimf(np.array([float(v)]),t)[0] for t in triangles])
    (dl,dm,dh),(ql,qm,qh),(cl,cm,ch),(pg,pm,pb),(pl,pmm,ph)=degrees
    high=max(min(dl,ql,ch,pg,pl),min(dl,ql,cm,pg),min(dm,ql,ch,pl),min(dl,qm,ch,pg),min(dm,ql,ch))
    medium=max(min(dm,qm,cm),min(dm,ql,cm,pmm),min(dl,qm,cm),min(dm,qm,ch,pmm))
    low=max(dh,qh,ph,min(dh,ql,cl),min(qh,cl),min(dh,qm,pmm),min(dm,qh,cl))
    total=low+medium+high
    score=(20*low+50*medium+85*high)/total if total else 50.
    return score,("Низкая" if score<40 else "Средняя" if score<70 else "Высокая")

def main(menu=False):
    OUT.mkdir(parents=True,exist_ok=True)
    np.random.seed(42); n=800
    df=pd.DataFrame(dict(delivery_delay=np.random.randint(0,31,n),quality_defects=np.random.uniform(0,20,n),completeness=np.random.uniform(70,100,n),price_deviation=np.random.uniform(-15,15,n),payment_delay=np.random.randint(0,61,n)))
    df.to_csv(OUT/"suppliers.csv",index=False)
    for row in [(2,1.5,99,-2,3),(8,4,94,2,10),(18,12,82,8,30),(25,17,75,12,50),(5,6,90,1,7)]: print(row,reliability_index(*row))
    df[["reliability_index","reliability_level"]]=pd.DataFrame([reliability_index(*row) for row in df.itertuples(index=False,name=None)],index=df.index)
    df.to_csv(OUT/"suppliers_result.csv",index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x=np.arange(31)
    for t,label in zip(SPECS["delivery_delay"][1],["Малая","Средняя","Большая"]): plt.plot(x,fuzz.trimf(x,t),label=label)
    plt.legend(); plt.xlabel("Задержка, дни"); plt.ylabel("Принадлежность"); plt.savefig(OUT/"delay.png"); plt.close()
    plt.hist(df.reliability_index,bins=20); plt.xlabel("Индекс надёжности"); plt.ylabel("Поставщики"); plt.savefig(OUT/"distribution.png"); plt.close()
    while menu:
        choice=input("1 Статистика | 2 График | 3 Оценить поставщика | 0 Выход: ")
        if choice=="0": break
        if choice=="1": print(df.describe())
        if choice=="2":
            import webbrowser
            webbrowser.open((OUT/"distribution.png").resolve().as_uri())
        if choice=="3":
            try: print(reliability_index(*(float(input(f"{k} {spec[0]}: ")) for k,spec in SPECS.items())))
            except ValueError as exc: print(exc)

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--menu",action="store_true"); main(parser.parse_args().menu)
