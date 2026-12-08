"""Запуск: python lessons.py credit|capacity|churn [--input]."""
import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import skfuzzy as fuzz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).parent / "results"
def metrics(y,p):
    return dict(accuracy=accuracy_score(y,p), precision=precision_score(y,p,zero_division=0), recall=recall_score(y,p,zero_division=0), f1=f1_score(y,p,zero_division=0))

def terms(x, low, high):
    z = np.clip((np.asarray(x,dtype=float)-low)/(high-low),0,1).reshape(-1)
    return [fuzz.trimf(z, points) for points in ([0,0,.5],[0,.5,1],[.5,1,1])]

def risk_rules(income, late):
    poor, middle, rich = terms(income,30000,200000)
    few, some, many = terms(late,0,7)
    a = np.maximum(np.minimum(rich,few), np.minimum(middle,few))
    b = np.maximum.reduce([np.minimum(poor,few),np.minimum(middle,some),np.minimum(rich,some),np.minimum(rich,many)])
    c = np.maximum.reduce([np.minimum(poor,many),np.minimum(poor,some),np.minimum(middle,many)])
    return (15*a+48*b+88*c)/(a+b+c)

def classify_pipe():
    return make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(32,16),max_iter=900,random_state=42))

def credit(out, interact):
    np.random.seed(42)
    n=500
    df=pd.DataFrame(dict(age=np.random.randint(18,70,n),income=np.random.randint(30000,200000,n),credit_count=np.random.randint(0,6,n),late_payments=np.random.randint(0,8,n)))
    y=((df.income.lt(60000).astype(int)+df.credit_count.ge(4).astype(int)+df.late_payments.ge(3).astype(int))>=2).astype(int)
    df.assign(risk=y).to_csv(out/"clients_raw.csv",index=False)
    tr,te=train_test_split(df.index,stratify=y,test_size=.2,random_state=42)
    model=classify_pipe().fit(df.loc[tr],y.loc[tr])
    scores=risk_rules(df.income,df.late_payments)
    comparison=pd.DataFrame({"Правила":metrics(y.loc[te],scores[te]>=50),"MLP":metrics(y.loc[te],model.predict(df.loc[te]))}).T
    comparison.to_csv(out/"metrics.csv")
    df.assign(risk=y,fuzzy=scores).to_csv(out/"clients.csv",index=False)
    plt.scatter(df.income,df.late_payments,c=y,alpha=.5)
    plt.xlabel("Доход, руб."); plt.ylabel("Количество просрочек"); plt.title("Кредитный риск клиентов")
    plt.tight_layout(); plt.savefig(out/"credit.png"); plt.close()
    case = dict(age=35,income=55000,credit_count=4,late_payments=3)
    if interact:
        case={k:int(input(k+" = ")) for k in case}
    prob=model.predict_proba(pd.DataFrame([case]))[0,1]
    print(comparison, "\nКлиент:", case, "Нечёткий балл:", risk_rules(case["income"],case["late_payments"])[0], "P(риск):",prob)
    print("По F1 на тесте лидирует",comparison.f1.idxmax(),". Правила объяснимы, но используют лишь два признака; число кредитов влияет на метку.")

def capacity(out, interact):
    rng=np.random.default_rng(42)
    dates=pd.date_range("2018-01-01",periods=97,freq="MS")
    phase=2*np.pi*(dates.month.to_numpy()-1)/12
    df=pd.DataFrame({"orders":rng.integers(80,160,97),"production_hours":rng.integers(900,1300,97),"available_hours":rng.integers(1200,1550,97),"staff":rng.integers(12,21,97),"maintenance_hours":rng.integers(20,120,97),"month":dates.month,"season_index":1+.15*np.sin(phase),"cos_month":np.cos(phase)},index=dates)
    y=(df.production_hours+2*df.orders+df.maintenance_hours)/(df.available_hours*(df.staff/16)**.25)*100*df.season_index+rng.normal(0,2,97)
    df.iloc[:96].assign(utilization=y.iloc[:96]).to_csv(out/"history.csv")
    df.iloc[[-1]].to_csv(out/"next_month_plan.csv")
    from sklearn.compose import TransformedTargetRegressor
    from sklearn.base import clone
    base=TransformedTargetRegressor(regressor=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(12,),solver="lbfgs",alpha=2,max_iter=1500,random_state=42)),transformer=StandardScaler())
    model=base.fit(df.iloc[:76],y.iloc[:76])
    pred=model.predict(df.iloc[76:96])
    quality={"MAE":mean_absolute_error(y.iloc[76:96],pred),"RMSE":np.sqrt(mean_squared_error(y.iloc[76:96],pred))}
    next_plan=df.iloc[[-1]].copy()
    if interact:
        for k in ["orders","production_hours","available_hours","staff","maintenance_hours"]:
            next_plan[k]=float(input(k+" = "))
    forecast=clone(base).fit(df.iloc[:96],y.iloc[:96]).predict(next_plan)[0]
    degrees=np.array(terms(forecast,60,130)).ravel()
    label=["недогрузка","норма","перегрузка"][degrees.argmax()]
    advice=["Заполнить свободные часы заказами","Сохранить текущий план","Перенести часть заказов или добавить смену"][degrees.argmax()]
    df.iloc[:96].assign(utilization=y.iloc[:96]).to_csv(out/"history.csv")
    pd.DataFrame([dict(**quality,forecast=forecast,category=label,recommendation=advice)]).to_csv(out/"forecast.csv",index=False)
    print(quality,next_plan.index[0],forecast,label,advice)

def churn_score(df):
    # Две независимые причины ухода: недовольство и платёжные затруднения.
    bad,mid,good=terms(df.service_score,1,10)
    short,avg,long=terms(df.payment_delay_days,0,30)
    high=np.maximum(bad,long)
    med=np.maximum(np.minimum(mid,short),avg)
    low=np.minimum(good,short)
    return (high*90+med*50+low*10)/(high+med+low)

def churn(out, interact):
    rng=np.random.default_rng(42)
    n=1800
    df=pd.DataFrame(dict(age=rng.integers(18,70,n),income=rng.integers(30000,180000,n),months_with_company=rng.integers(1,80,n),complaints=rng.poisson(1.5,n),service_score=rng.integers(1,11,n),payment_delay_days=rng.integers(0,31,n),tariff=rng.choice(["standard","premium"],n),channel=rng.choice(["web","office","mobile"],n)))
    logits=-1+.24*(5-df.service_score)+.09*(df.payment_delay_days-10)+.47*df.complaints-.012*df.months_with_company
    y=pd.Series(rng.binomial(1,1/(1+np.exp(-logits))))
    df.loc[rng.choice(n,70,replace=False),"service_score"]=np.nan
    df.loc[rng.choice(n,50,replace=False),"channel"]=np.nan
    df.assign(churn=y).to_csv(out/"clients.csv",index=False)
    tr,te=train_test_split(df.index,test_size=.2,random_state=42,stratify=y)
    median=df.loc[tr,"service_score"].median()
    def features(raw, hybrid):
        x=raw.copy()
        if hybrid:
            x["fuzzy_risk"]=churn_score(x.fillna({"service_score":median}))
        return x
    results=[]
    validation=[]
    inner,valid=train_test_split(tr,test_size=.20,stratify=y.loc[tr],random_state=17)
    median=df.loc[inner,"service_score"].median()
    for hybrid in [False,True]:
        x=features(df,hybrid)
        num=x.select_dtypes("number").columns
        prep=ColumnTransformer([("num",make_pipeline(SimpleImputer(),StandardScaler()),num),("cat",make_pipeline(SimpleImputer(strategy="most_frequent"),OneHotEncoder(handle_unknown="ignore")),["tariff","channel"])])
        model=make_pipeline(prep,MLPClassifier(hidden_layer_sizes=(24,),early_stopping=True,max_iter=500,random_state=42))
        model.fit(x.loc[inner],y.loc[inner])
        validation.append(f1_score(y.loc[valid],model.predict(x.loc[valid]),zero_division=0))
        model.fit(x.loc[tr],y.loc[tr])
        results.append(metrics(y.loc[te],model.predict(x.loc[te])))
        joblib.dump((model,hybrid,median),out/f"variant_{int(hybrid)}.joblib")
    table=pd.DataFrame(results,index=["MLP","MLP + fuzzy"]).assign(validation_f1=validation)
    table.to_csv(out/"metrics.csv")
    best=int(np.argmax(validation))
    joblib.dump(joblib.load(out/f"variant_{best}.joblib"),out/"best.joblib")
    model,hybrid,median=joblib.load(out/"best.joblib")
    row=df.iloc[[0]].copy()
    if interact:
        for k in row:
            v=input(k+" = ")
            row[k]=v if k in ["tariff","channel"] else float(v)
    p=model.predict_proba(features(row,hybrid))[0,1]
    print(table,"\nВероятность ухода:",p,"Предложить помощь менеджера" if p>=.5 else "Продолжить обычное обслуживание")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("task",choices=["credit","capacity","churn"])
    parser.add_argument("--input",action="store_true")
    args=parser.parse_args()
    out=ROOT/args.task
    out.mkdir(parents=True,exist_ok=True)
    globals()[args.task](out,args.input)
