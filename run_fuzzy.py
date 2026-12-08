"""Полная сборка вычисляемых материалов. Запуск из корня: python run_fuzzy.py"""
from pathlib import Path
import subprocess
import sys
import os

ROOT=Path(__file__).parent.resolve()
F=ROOT/"fuzzy"
LOG=F/"logs"
def step(folder,name,args):
    LOG.mkdir(exist_ok=True)
    env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8")
    print(f"Выполняется {name}. Журнал: {LOG/name}.txt",flush=True)
    with (LOG/(name+".txt")).open("w",encoding="utf8") as log:
        proc=subprocess.run([sys.executable,*args],cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT)
    if proc.returncode:
        raise SystemExit(f"Остановка на {name}. Подробности в {LOG/(name+'.txt')}")

if __name__=="__main__":
    for i in range(4,9): step(F/"practice",f"practice_{i}",[f"task{i}.py"])
    for task in ("credit","capacity","churn"): step(F,task,["lessons.py",task])
    step(F,"lesson_report",["lesson_report.py"])
    step(F,"suppliers",["suppliers.py"])
    step(F/"production","production_tests",["-m","pytest","-q"])
    step(F/"production","production_analysis",["analyze.py"])
    step(F/"investment","investment",["train.py"])
    step(F/"investment","sector_review",["sector_review.py"])
    print("Расчёты и отчёты готовы.")
