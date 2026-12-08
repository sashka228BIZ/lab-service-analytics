"""Ошибки классификации по отраслям на отложенной выборке."""
from pathlib import Path
import pandas as pd

RESULTS = Path(__file__).resolve().parent / "results"


def summarize():
    projects = pd.read_csv(RESULTS / "data_clean.csv")
    predictions = pd.read_csv(RESULTS / "predictions.csv", index_col=0)
    cases = predictions.join(projects[["sector", "risk_class"]], validate="one_to_one")
    if not cases["actual"].eq(cases["risk_class"]).all():
        raise ValueError("Идентификаторы проектов и прогнозов не совпадают")
    high = cases["actual"].eq(2)
    missed = high & cases["predicted"].ne(2)
    errors = cases["predicted"].ne(cases["actual"])
    cases = cases.assign(actual_high=high, missed_high=missed, loss=errors.astype(int) + 4 * missed)
    return cases.groupby("sector").agg(
        projects=("actual", "size"), high_risk=("actual_high", "sum"),
        missed_high=("missed_high", "sum"), total_loss=("loss", "sum"),
        loss_per_project=("loss", "mean")
    ).sort_values("loss_per_project", ascending=False)


if __name__ == "__main__":
    table = summarize()
    table.to_csv(RESULTS / "sector_review.csv")
    print(table.to_string())
