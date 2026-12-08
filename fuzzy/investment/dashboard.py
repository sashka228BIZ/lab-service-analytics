import json
import joblib
import pandas as pd
import streamlit as st
from sector_review import summarize
from engine import LIMITS,SECTORS,OUT,evaluate_case,simulate

st.set_page_config(page_title="Инвестиционные риски",layout="wide")
st.title("Оценка инвестиционных проектов")
if not (OUT/"best.joblib").exists():
    st.info("Сначала выполните python train.py"); st.stop()
bundle=joblib.load(OUT/"best.joblib")
tabs=st.tabs(["Данные","Нечёткая модель","Метрики","SHAP","What-if","Новый проект"])
data=pd.read_csv(OUT/"data_clean.csv")
with tabs[0]: st.dataframe(data)
with tabs[1]:
    st.image(str(OUT/"surface.png")); st.dataframe(pd.read_csv(OUT/"sensitivity.csv"))
with tabs[2]:
    st.dataframe(pd.read_csv(OUT/"model_comparison.csv"))
    st.subheader("Потери на тестовой выборке по отраслям")
    st.caption("Пропуск высокого риска — 5 единиц потерь, другая ошибка — 1.")
    st.dataframe(summarize())

with tabs[3]:
    for k in ["summary","waterfall","classes"]: st.image(str(OUT/f"shap_{k}.png"))
with tabs[4]:
    i=st.number_input("Строка проекта",0,len(data)-1,0)
    base=data.iloc[i].to_dict(); changed=base.copy()
    for k in ["payback_period","market_volatility"]:
        changed[k]=st.slider(k,float(LIMITS[k][0]),float(LIMITS[k][1]),float(base[k]))
    st.write("До",evaluate_case(bundle,base)); st.write("После",evaluate_case(bundle,changed))
    st.bar_chart(simulate(bundle,changed).risk_class.value_counts())
with tabs[5]:
    with st.form("project"):
        row={k:st.number_input(k,float(lo),float(hi),float((lo+hi)/2)) for k,(lo,hi) in LIMITS.items()}
        row["sector"]=st.selectbox("Отрасль",SECTORS)
        if st.form_submit_button("Рассчитать"): st.json(evaluate_case(bundle,row))
