from pathlib import Path
import numpy as np
import pandas as pd
import skfuzzy as fuzz

ROOT=Path(__file__).parent
OUT=ROOT/"results"
LIMITS={"project_cost":(1,100),"expected_profit":(.5,150),"payback_period":(1,10),"team_experience":(0,20),"market_volatility":(0,100),"technology_readiness":(1,9),"competition_level":(1,10),"strategic_fit":(1,10),"regulatory_risk":(0,100)}
SECTORS=["производство","ИТ","логистика","энергетика"]
SUB={"financial":["margin","payback"],"market":["volatility","regulation","competition"],"organization":["experience","readiness","strategy"]}
# Уровни входов нормированы по риску: 0 благоприятно, 1 умеренно, 2 неблагоприятно.
RULES=[]
for group,keys in SUB.items():
    RULES.extend([(group,"and",[(k,0) for k in keys],15),(group,"or",[(k,1) for k in keys],50),(group,"or",[(k,2) for k in keys],76),(group,"and",[(k,2) for k in keys[:2]],95),(group,"and",[(keys[0],0),(keys[1],1)],35)])
RULES.extend([
    ("final","and",[(g,0) for g in SUB],10),
    ("final","or",[(g,1) for g in SUB],48),
    ("final","or",[(g,2) for g in SUB],82),
    ("final","and",[("financial",2),("market",2)],97),
    ("final","and",[("market",2),("organization",2)],93),
    ("final","and",[("financial",2),("organization",2)],94),
    ("final","and",[("market",0),("financial",1)],37),
    ("final","and",[("financial",0),("organization",1)],33),
    ("final","and",[("financial",1),("market",1),("organization",1)],55)])

def generate(n=2400):
    rng=np.random.default_rng(42)
    df=pd.DataFrame({k:rng.uniform(*bounds,n) for k,bounds in LIMITS.items()})
    df["sector"]=rng.choice(SECTORS,n)
    # Отраслевые риски и недостаток финансовой/организационной устойчивости повышают класс.
    latent=(.28*df.market_volatility/100+.2*df.regulatory_risk/100+.2*(df.payback_period-1)/9+.15*(1-df.expected_profit/(df.expected_profit+df.project_cost))+.1*(1-df.strategic_fit/10)+.07*(1-df.technology_readiness/9)+rng.normal(0,.045,n))
    df["risk_class"]=np.digitize(latent,latent.quantile([.60,.85]))
    for k in ["project_cost","team_experience","regulatory_risk"]:
        df.loc[rng.choice(n,n//20,replace=False),k]=np.nan
    idx=rng.choice(n,round(n*.03),replace=False); df.loc[idx,"expected_profit"]*=8
    return df

def cleaner(train):
    # Медиана устойчива к искусственным выбросам, все границы вычисляются по train.
    x=train[list(LIMITS)]; q1,q3=x.quantile(.25),x.quantile(.75)
    return {k:[float(x[k].median()),max(lo,float(q1[k]-1.5*(q3[k]-q1[k]))),min(hi,float(q3[k]+1.5*(q3[k]-q1[k])))] for k,(lo,hi) in LIMITS.items()}

def clean(df,params):
    df=df.copy()
    for k,(median,lo,hi) in params.items(): df[k]=df[k].fillna(median).clip(lo,hi)
    return df

def derive(df):
    return df.assign(profitability=df.expected_profit/df.project_cost*100,roi_index=df.expected_profit/(df.project_cost/df.payback_period),risk_density=(df.market_volatility+df.regulatory_risk+10*df.competition_level)/3,capability_score=df.team_experience*df.technology_readiness*df.strategic_fit)

def fuzzy(df):
    inputs=dict(margin=df.project_cost/(df.expected_profit+df.project_cost),payback=(df.payback_period-1)/9,volatility=df.market_volatility/100,regulation=df.regulatory_risk/100,competition=(df.competition_level-1)/9,experience=1-df.team_experience/20,readiness=(9-df.technology_readiness)/8,strategy=(10-df.strategic_fit)/9)
    log={}
    for group in [*SUB,"final"]:
        total=np.zeros(len(df)); weights=np.zeros(len(df))
        for i,(target,op,terms,score) in enumerate(RULES,1):
            if target!=group: continue
            values=[fuzz.trimf(np.asarray(inputs[k]),[[0,0,.5],[0,.5,1],[.5,1,1]][term]) for k,term in terms]
            w=(np.minimum if op=="and" else np.maximum).reduce(values)
            log[f"R{i:02}"]=w; weights+=w; total+=w*score
        # Если все входы лежат точно на противоположных плечах, OR высокого риска покрывает случай.
        inputs[group]=total/weights/100
    return inputs["final"]*100,pd.DataFrame(log,index=df.index)

def features(df,hybrid):
    x=derive(df).drop(columns="risk_class",errors="ignore")
    if hybrid: x["fuzzy_risk"]=fuzzy(df)[0]
    return pd.get_dummies(x,columns=["sector"],dtype=float).reindex(columns=[*x.drop(columns="sector").columns,*["sector_"+s for s in SECTORS]],fill_value=0)

def decision(probs,threshold):
    # Класс 2 — дорогой пропуск высокого риска. Среди прочих выбираем наиболее вероятный.
    return np.where(probs[:,2]>=threshold,2,np.argmax(probs[:,:2],axis=1))

def costs(y,pred):
    y=np.asarray(y)
    return np.where(pred==y,0,np.where((y==2)&(pred!=2),5,1))

def evaluate_case(bundle,row):
    df=clean(pd.DataFrame([row]),bundle["cleaner"]); risk,log=fuzzy(df)
    probs=bundle["model"].predict_proba(features(df,bundle["hybrid"]))
    return {"fuzzy_risk":float(risk[0]),"class":int(decision(probs,bundle["threshold"])[0]),"probabilities":probs[0].tolist(),"rules":log.iloc[0][log.iloc[0]>0].sort_values(ascending=False).round(3).to_dict()}

def simulate(bundle,row):
    rng=np.random.default_rng(123)
    cases=pd.DataFrame([row]*500)
    for k,(lo,hi) in LIMITS.items(): cases[k]=np.clip(rng.normal(row[k],.03*(hi-lo),500),lo,hi)
    data=clean(cases,bundle["cleaner"])
    probs=bundle["model"].predict_proba(features(data,bundle["hybrid"]))
    return pd.DataFrame(dict(fuzzy_risk=fuzzy(data)[0],risk_class=decision(probs,bundle["threshold"])))
