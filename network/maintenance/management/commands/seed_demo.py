import json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from maintenance.models import Equipment, MaintenanceRequest

class Command(BaseCommand):
    help="Добавить демонстрационное оборудование без дубликатов"
    def handle(self,*args,**options):
        for row in json.loads((settings.BASE_DIR/"data"/"equipment.json").read_text(encoding="utf8")):
            number=row.pop("inventory_number")
            Equipment.objects.get_or_create(inventory_number=number,defaults=row)
        machine=Equipment.objects.get(inventory_number="ЛАБ-02")
        MaintenanceRequest.objects.get_or_create(equipment=machine,description="Нестабильное выходное напряжение",defaults={"priority":"critical"})
        self.stdout.write(f"Оборудование: {Equipment.objects.count()}, заявки: {MaintenanceRequest.objects.count()}")
