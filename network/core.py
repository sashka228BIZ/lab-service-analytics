from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Equipment:
    inventory_number: str
    name: str
    equipment_type: str
    department: str
    production_year: int
    status: str = "working"

    def show_info(self):
        print(self.inventory_number, self.name, self.department, self.status)

    def change_status(self, new_status):
        if new_status not in {"working", "repair", "broken"}:
            raise ValueError("Неизвестное состояние")
        self.status = new_status

    def needs_repair(self):
        return self.status in {"repair", "broken"}


@dataclass
class MaintenanceRequest:
    request_id: int
    equipment: Equipment
    description: str
    priority: str = "medium"
    status: str = field(default="new", init=False)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc), init=False)

    def __post_init__(self):
        if not self.description.strip():
            raise ValueError("Описание заявки не может быть пустым")
        self.change_priority(self.priority)

    def change_priority(self, priority):
        if priority not in {"low", "medium", "high", "critical"}:
            raise ValueError("Недопустимый приоритет")
        self.priority = priority

    def start(self):
        if self.status != "new":
            raise ValueError("Можно начать только новую заявку")
        self.status = "in_progress"

    def complete(self):
        if self.status != "in_progress":
            raise ValueError("Завершить можно только заявку в работе")
        self.status = "completed"

    def cancel(self):
        if self.status == "completed":
            raise ValueError("Завершённую заявку отменить нельзя")
        self.status = "cancelled"


class MaintenanceService:
    def __init__(self):
        self.requests = {}

    def add_request(self, request):
        if request.request_id in self.requests:
            raise ValueError("Номер занят")
        self.requests[request.request_id] = request

    def get_request(self, request_id):
        return self.requests.get(request_id)

    def get_all(self):
        return list(self.requests.values())

    def by_status(self, status):
        return [r for r in self.get_all() if r.status == status]

    def by_priority(self, priority):
        return [r for r in self.get_all() if r.priority == priority]
