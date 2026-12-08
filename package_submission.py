"""Собирает проверенный архив из результатов текущей рабочей папки."""
import csv
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent.resolve()

def main():
    required = [
        "network/evidence/compose_verified.json",
        "fuzzy/results/credit/metrics.csv", "fuzzy/results/capacity/forecast.csv",
        "fuzzy/results/churn/best.joblib", "fuzzy/results/churn/metrics.csv",
        "fuzzy/production/results/production_report.pdf",
        "fuzzy/investment/results/best.joblib", "fuzzy/investment/results/optuna.csv",
        "fuzzy/investment/results/model_comparison.csv", "fuzzy/investment/results/monte_carlo.csv",
        "fuzzy/investment/results/investment_report.pdf", "fuzzy/investment/results/investment_report.xlsx",
        "fuzzy/investment/results/shap_summary.png", "fuzzy/investment/results/shap_waterfall.png",
        "fuzzy/investment/results/shap_classes.png",
    ]
    missing = [name for name in required if not (ROOT/name).is_file() or not (ROOT/name).stat().st_size]
    if missing:
        raise SystemExit("Отсутствуют результаты:\n" + "\n".join(missing))
    for filename,count in [("optuna.csv",30),("model_comparison.csv",6),("monte_carlo.csv",500)]:
        with (ROOT/"fuzzy/investment/results"/filename).open(encoding="utf-8-sig",newline="") as src:
            if len(list(csv.DictReader(src))) != count:
                raise ValueError(f"{filename}: ожидается {count} записей")
    evidence=json.loads((ROOT/required[0]).read_text(encoding="utf8"))
    if not (evidence["health"]["status"]=="ok" and evidence["audit_count"]>0 and "passed" in evidence["tests"]):
        raise ValueError("Нет успешного подтверждения проверки сети")
    dest=ROOT/"semester_submission.zip"
    temp=dest.with_suffix(".partial")
    exclude={".git",".pytest_cache",".venv","__pycache__"}
    with zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            rel=path.relative_to(ROOT)
            if path.is_file() and not exclude.intersection(rel.parts) and path not in (dest,temp) and path.suffix not in {".sqlite3",".pyc"}:
                archive.write(path,rel)
    with zipfile.ZipFile(temp) as archive:
        if archive.testzip(): raise ValueError("Ошибка проверки ZIP")
    temp.replace(dest)
    print(dest)

if __name__=="__main__":
    main()
