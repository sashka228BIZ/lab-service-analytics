import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import seaborn as sns
import skfuzzy as fuzz
from optimization import fit_centers
from sklearn.metrics import silhouette_score,mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from data_pipeline import generate
from model import CFG,ROOT,NAMES,GRID,SETS,Membership,MamdaniSystem,SugenoSystem

def main():
    out=ROOT/"results"; out.mkdir(exist_ok=True)
    df=generate()
    df.to_csv(out/"production.csv",index=False)
    stats=df.describe().T
    q1,q3=df.quantile(.25),df.quantile(.75)
    stats["missing"]=df.isna().sum()
    stats["dtype"]=df.dtypes.astype(str)
    stats["IQR_flags"]=((df<q1-1.5*(q3-q1))|(df>q3+1.5*(q3-q1))).sum()
    for k,(lo,hi) in CFG["ranges"].items():
        stats.loc[k,"outside_range"]=(~df[k].between(lo,hi)).sum()
    stats.to_csv(out/"data_checks.csv")
    df.corr().to_csv(out/"correlations.csv")
    def save(name):
        plt.tight_layout(); plt.savefig(out/(name+".png"),dpi=140); plt.close()
    sns.heatmap(df.corr(),cmap="coolwarm",center=0); save("correlation")
    sns.histplot(df.expert_risk); save("expert_distribution")
    sns.scatterplot(data=df,x="downtime_pct",y="expert_risk",hue="defect_rate",legend=False); save("downtime")
    sns.boxplot(data=df,x=pd.qcut(df.utilization,4,labels=["I","II","III","IV"]),y="expert_risk"); save("load_groups")
    train,test=train_test_split(df,test_size=.25,random_state=42)
    centers=fit_centers(train)
    (out/"parameters.json").write_text(json.dumps(centers.tolist()))
    mam,sug=MamdaniSystem(centers),SugenoSystem(centers)
    predictions=test[["expert_risk"]].copy()
    predictions["before"]=MamdaniSystem().predict(test)
    predictions["mamdani"]=mam.predict(test); predictions["sugeno"]=sug.predict(test)
    predictions.to_csv(out/"holdout.csv")
    sns.scatterplot(data=predictions,x="mamdani",y="sugeno"); plt.plot([0,100],[0,100],"k--"); save("methods")
    fig,axes=plt.subplots(4,2,figsize=(11,12))
    for k,ax in zip(NAMES,axes.flat):
        lo,hi=CFG["ranges"][k]
        x=np.linspace(lo,hi,201) if k!="overdue_orders" else np.arange(41)
        dummy={j:np.full(len(x),CFG["ranges"][j][0]) for j in NAMES}
        dummy[k]=x; deg=mam.membership.degrees(dummy)
        for t in range(3): ax.plot(x,deg[f"{k}:{t}"],label=["низкий","средний","высокий"][t])
        ax.set_title(k); ax.legend(fontsize=7)
    for s,label in zip(SETS,CFG["categories"]): axes.flat[6].plot(GRID,s,label=label)
    axes.flat[6].legend(); axes.flat[7].axis("off"); save("memberships")
    graph=nx.DiGraph()
    for rule in CFG["rules"]:
        for term in rule["conditions"]: graph.add_edge(term,rule["id"])
        graph.add_edge(rule["id"],CFG["categories"][rule["level"]])
    for node in graph:
        graph.nodes[node]["layer"]=0 if ":" in node else (1 if node.startswith("R") else 2)
    plt.figure(figsize=(12,15)); nx.draw_networkx(graph,nx.multipartite_layout(graph,subset_key="layer"),font_size=7,node_size=500,arrowsize=7); save("rules")
    scaler=StandardScaler().fit(df[NAMES]); x=scaler.transform(df[NAMES]); records=[]; variants={}
    for k in range(2,7):
        cn,u,_,_,_,_,fpc=fuzz.cluster.cmeans(x.T,k,2,.001,400,seed=42)
        labels=u.argmax(axis=0)
        silhouette=silhouette_score(x,labels,sample_size=1200,random_state=42)
        records.append(dict(k=k,FPC=fpc,silhouette=silhouette)); variants[k]=(cn,u)
    table=pd.DataFrame(records); table.to_csv(out/"clusters.csv",index=False)
    k=int(table.loc[table.silhouette.idxmax(),"k"])
    cn,u=variants[k]; profiles=pd.DataFrame(scaler.inverse_transform(cn),columns=NAMES)
    profiles["risk"]=mam.predict(profiles.assign(overdue_orders=profiles.overdue_orders.round()))
    profiles["regime"]=[mam.classify(v) for v in profiles.risk]
    profiles.to_csv(out/"centers.csv",index=False); pd.DataFrame(u.T).head(12).to_csv(out/"cluster_membership.csv")
    lines=["# Производственный риск цеха","1600 синтетических наблюдений. min для И, max для ИЛИ. Параметры настроены только по обучающей части.","","MAE на отложенных наблюдениях:"]
    for col in ["before","mamdani","sugeno"]: lines.append(f"- {col}: {mean_absolute_error(predictions.expert_risk,predictions[col]):.3f}")
    lines.extend(["",f"По максимуму silhouette выбрано {k} кластеров. Центры в физических единицах и режимы:",profiles.to_string(index=False),"","Мамдани объединяет усечённые выходные множества, Сугено усредняет константы правил. Обе оценки проверены по синтетической экспертной разметке."])
    (out/"report.md").write_text("\n".join(lines),encoding="utf8")

    from pdf_report import export
    export(out)

if __name__=="__main__": main()
