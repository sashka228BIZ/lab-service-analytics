import json
import sqlite3
from pathlib import Path
from html.parser import HTMLParser
from core import Equipment, MaintenanceRequest, MaintenanceService

DATA = Path(__file__).parent / "data"


class TableReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.records = []
        self.cells = []
        self.value = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells = []
        if tag == "td":
            self.value = ""

    def handle_data(self, data):
        if self.value is not None:
            self.value += data

    def handle_endtag(self, tag):
        if tag == "td":
            self.cells.append(self.value.strip())
            self.value = None
        if tag == "tr" and self.cells:
            self.records.append(dict(zip(("inventory_number", "name", "status"), self.cells, strict=True)))


def main():
    machines = [Equipment(**row) for row in json.loads((DATA / "equipment.json").read_text(encoding="utf8"))]
    parser = TableReader()
    parser.feed((DATA / "equipment.html").read_text(encoding="utf8"))
    (DATA / "parsed_equipment.json").write_text(json.dumps(parser.records, ensure_ascii=False, indent=2), encoding="utf8")
    service = MaintenanceService()
    catalog = {machine.inventory_number: machine for machine in machines}
    requests = [
        ("ЛАБ-01", "Проверить калибровку каналов", "high"),
        ("ЛАБ-02", "Нестабильное выходное напряжение", "critical"),
        ("ЛАБ-03", "Проверить температуру сопла", "low"),
        ("ЛАБ-02", "Заменить разъём подключения нагрузки", "medium"),
    ]
    for number, (inventory, description, priority) in enumerate(requests, 1):
        service.add_request(MaintenanceRequest(number, catalog[inventory], description, priority))
    service.get_request(2).start()
    service.get_request(3).start()
    service.get_request(3).complete()
    lines = ["Требуют ремонта"] + [m.name for m in machines if m.needs_repair()] + ["Срочные открытые заявки"]
    lines.extend(f"{r.request_id}. {r.equipment.name} — {r.description} ({r.priority}, {r.status})"
                 for r in service.get_all() if r.priority in {"high","critical"} and r.status in {"new","in_progress"})
    with sqlite3.connect(":memory:") as db:
        db.executescript((DATA / "schema.sql").read_text(encoding="utf8"))
        db.executemany("INSERT INTO equipment VALUES(?,?,?)", [(i,m.inventory_number,m.name) for i,m in enumerate(machines,1)])
        equipment_ids = {m.inventory_number: i for i, m in enumerate(machines, 1)}
        db.executemany("INSERT INTO maintenance_request VALUES(?,?,?,?,?)", [(r.request_id,equipment_ids[r.equipment.inventory_number],r.description,r.priority,r.status) for r in service.get_all()])
        for query in (DATA / "queries.sql").read_text(encoding="utf8").split(";"):
            if query.strip():
                lines.extend([query.strip().splitlines()[0], *map(str, db.execute(query))])
    report = "\n".join(lines)
    print(report)
    (DATA / "report.txt").write_text(report, encoding="utf8")


if __name__ == "__main__":
    main()
