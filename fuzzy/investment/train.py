import json
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import optuna
import pandas as pd
import shap
from sklearn.base import BaseEstimator,TransformerMixin,clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split,StratifiedKFold,cross_val_score,cross_val_predict
from sklearn.ensemble import RandomForestClassifier,GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,matthews_corrcoef,confusion_matrix,ConfusionMatrixDisplay
from engine import OUT,ROOT,LIMITS,SECTORS,RULES,generate,cleaner,clean,features,fuzzy,decision,costs,simulate,evaluate_case

def save(name):
    plt.tight_layout(); plt.savefig(OUT/(name+".png"),dpi=135,bbox_inches="tight"); plt.close()

def main():
    from preprocessing import Prepare
    OUT.mkdir(exist_ok=True)
    raw=generate(); raw.to_csv(OUT/"data_raw.csv",index=False)
    y=raw.pop("risk_class")
    tr,te=train_test_split(raw.index,stratify=y,test_size=.2,random_state=42)
    X,Y=raw.loc[tr],y.loc[tr]
    params=cleaner(X); data=clean(raw,params); data.assign(risk_class=y).to_csv(OUT/"data_clean.csv",index=False)
    data.corr(numeric_only=True).pipe(lambda x: plt.imshow(x,cmap="coolwarm",vmin=-1,vmax=1))
    cols=list(LIMITS); plt.xticks(range(len(cols)),cols,rotation=90,fontsize=7); plt.yticks(range(len(cols)),cols,fontsize=7); plt.colorbar(); save("correlation")
    data.assign(risk_class=y).boxplot(column="market_volatility",by="risk_class"); plt.suptitle(""); save("class_boxplot")
    data.payback_period.hist(bins=25); plt.xlabel("Срок окупаемости, лет"); save("payback_hist")
    y.value_counts().sort_index().plot.bar(); plt.xlabel("Класс риска"); plt.ylabel("Проекты"); save("classes")
    cv=StratifiedKFold(5,shuffle=True,random_state=42)
    def mlp(trial):
        return MLPClassifier(hidden_layer_sizes=(trial.suggest_categorical("width",[16,32,64]),),alpha=trial.suggest_float("alpha",.0001,.1,log=True),learning_rate_init=trial.suggest_float("lr",.0005,.008,log=True),random_state=42,max_iter=400,early_stopping=True)
    def objective(trial):
        pipe=make_pipeline(Prepare(True),StandardScaler(),mlp(trial))
        return cross_val_score(pipe,X,Y,cv=cv,scoring="f1_macro").mean()
    study=optuna.create_study(direction="maximize",sampler=optuna.samplers.TPESampler(seed=42))
    study.optimize(objective,n_trials=30)
    study.trials_dataframe().to_csv(OUT/"optuna.csv",index=False)
    models={"MLP":mlp(optuna.trial.FixedTrial(study.best_params)),"RF":RandomForestClassifier(n_estimators=150,min_samples_leaf=3,random_state=42,n_jobs=-1),"GB":GradientBoostingClassifier(random_state=42)}
    results=[]; winner=None; best_key=None
    for name,est in models.items():
        for hybrid in (False,True):
            tag=f"{name}_{int(hybrid)}"
            pipe=make_pipeline(Prepare(hybrid),StandardScaler(),clone(est))
            oof=cross_val_predict(pipe,X,Y,cv=cv,method="predict_proba")
            values=[(costs(Y,decision(oof,t)).mean(),t) for t in np.arange(.05,.81,.025)]
            loss,t=min(values); cvf=f1_score(Y,decision(oof,t),average="macro")
            pipe.fit(X,Y); prob=pipe.predict_proba(raw.loc[te]); pred=decision(prob,t); actual=y.loc[te]
            cm=confusion_matrix(actual,pred,labels=[0,1,2])
            ConfusionMatrixDisplay(cm).plot(colorbar=False); plt.title(tag); save("confusion_"+tag)
            results.append(dict(model=tag,threshold=t,cv_loss=loss,cv_f1_macro=cvf,accuracy=accuracy_score(actual,pred),precision_macro=precision_score(actual,pred,average="macro",zero_division=0),recall_macro=recall_score(actual,pred,average="macro"),f1_macro=f1_score(actual,pred,average="macro"),roc_auc_ovr=roc_auc_score(actual,prob,multi_class="ovr"),mcc=matthews_corrcoef(actual,pred),test_loss=costs(actual,pred).mean()))
            # Выбор по обучающим OOF-прогнозам, тест остаётся независимой оценкой.
            if best_key is None or (loss,-cvf)<best_key:
                best_key=(loss,-cvf); winner=(tag,hybrid,pipe,t)
    table=pd.DataFrame(results); table.to_csv(OUT/"model_comparison.csv",index=False)
    tag,hybrid,pipe,t=winner
    model=make_pipeline(pipe.steps[1][1],pipe.steps[2][1])
    bundle=dict(model=model,hybrid=hybrid,threshold=float(t),cleaner=params,name=tag)
    joblib.dump(bundle,OUT/"best.joblib")
    xt=features(data.loc[te],hybrid)
    probs=model.predict_proba(xt)
    predictions=pd.DataFrame(probs,index=te,columns=["p_low","p_medium","p_high"]).assign(actual=y.loc[te],predicted=decision(probs,t))
    predictions.to_csv(OUT/"predictions.csv")
    def probability(arr):
        return model.predict_proba(pd.DataFrame(arr,columns=xt.columns))
    background=features(data.loc[tr],hybrid).sample(40,random_state=42)
    explainer=shap.Explainer(probability,background,algorithm="permutation",seed=42,output_names=["низкий","средний","высокий"])
    exp=explainer(xt.iloc[:30],max_evals=2*len(xt.columns)+1)
    shap.plots.beeswarm(exp[:,:,2],show=False); save("shap_summary")
    shap.plots.waterfall(exp[0,:,2],show=False); save("shap_waterfall")
    magnitude=pd.DataFrame(np.abs(exp.values).mean(axis=0),index=xt.columns,columns=["низкий","средний","высокий"])
    magnitude.plot.barh(figsize=(9,7)); plt.xlabel("Среднее |SHAP|"); save("shap_classes")
    row=data.loc[te[0]].to_dict()
    changed=dict(row,payback_period=min(10,row["payback_period"]+2))
    case={"original":row,"changed":changed,"before":evaluate_case(bundle,row),"after":evaluate_case(bundle,changed)}
    (OUT/"scenario.json").write_text(json.dumps(case,ensure_ascii=False,indent=2),encoding="utf8")
    sim=simulate(bundle,row); sim.to_csv(OUT/"monte_carlo.csv",index=False)
    sensitivity=[]
    for k,(lo,hi) in LIMITS.items():
        for factor in [.8,1.2]:
            changed=dict(row); changed[k]=np.clip(row[k]*factor,lo,hi)
            sensitivity.append(dict(input=k,factor=factor,**{a:b for a,b in evaluate_case(bundle,changed).items() if a in ["fuzzy_risk","class"]}))
    pd.DataFrame(sensitivity).to_csv(OUT/"sensitivity.csv",index=False)
    from matplotlib import cm
    a,b=np.meshgrid(np.linspace(1,10,35),np.linspace(0,100,35))
    grid=pd.DataFrame([row]*a.size); grid["payback_period"]=a.ravel(); grid["market_volatility"]=b.ravel()
    fig=plt.figure(); ax=fig.add_subplot(projection="3d"); ax.plot_surface(a,b,fuzzy(grid)[0].reshape(a.shape),cmap=cm.viridis); ax.set(xlabel="Окупаемость",ylabel="Волатильность",zlabel="Риск"); save("surface")
    from reports import export
    export()

if __name__=="__main__": main()
