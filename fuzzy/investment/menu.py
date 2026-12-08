import json
import webbrowser
import joblib
import pandas as pd
from engine import OUT,LIMITS,SECTORS,evaluate_case,simulate

def main():
    bundle=joblib.load(OUT/"best.joblib")
    base=json.loads((OUT/"scenario.json").read_text(encoding="utf8"))["original"]
    while True:
        print("1 Данные | 2 Метрики | 3 Правила проекта | 4 Новый проект | 5 What-if | 6 Монте-Карло | 7 Чувствительность | 8 SHAP | 9 PDF | 10 Excel | 0 Выход")
        c=input("> ")
        if c=="0": break
        if c in ("1","2","7"):
            file={"1":"data_clean.csv","2":"model_comparison.csv","7":"sensitivity.csv"}[c]
            print(pd.read_csv(OUT/file).head(20).to_string(index=False))
        if c=="3": print(evaluate_case(bundle,base)["rules"])
        if c in ("4","5"):
            row=base.copy()
            try:
                for k in (LIMITS if c=="4" else ("payback_period","market_volatility")):
                    v=float(input(f"{k} {LIMITS[k]}: "))
                    if not LIMITS[k][0]<=v<=LIMITS[k][1]: raise ValueError("Вне диапазона")
                    row[k]=v
                if c=="4":
                    row["sector"]=input("Отрасль "+str(SECTORS)+": ")
                    if row["sector"] not in SECTORS: raise ValueError("Неизвестная отрасль")
                print("Исходный:",evaluate_case(bundle,base),"Новый:",evaluate_case(bundle,row))
            except ValueError as err: print(err)
        if c=="6": print(simulate(bundle,base).describe())
        if c in ("8","9","10"):
            file={"8":"shap_waterfall.png","9":"investment_report.pdf","10":"investment_report.xlsx"}[c]
            webbrowser.open((OUT/file).resolve().as_uri())

if __name__=="__main__": main()
