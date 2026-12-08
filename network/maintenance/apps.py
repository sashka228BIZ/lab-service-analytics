import os
from datetime import datetime, timezone
from django.apps import AppConfig
from django.db import transaction
from django.db.models.signals import post_save, post_delete
from pymongo import MongoClient

def audit(instance, event):
    payload = {"event_type":event, "request_id":instance.pk, "date":datetime.now(timezone.utc), "payload":{"equipment_id":instance.equipment_id,"priority":instance.priority,"status":instance.status,"description":instance.description}}
    def write():
        with MongoClient(os.getenv("MONGO_URL","mongodb://localhost:27017"),serverSelectionTimeoutMS=4000) as client:
            client.workshop.audit_events.insert_one(payload)
    transaction.on_commit(write)

def saved(sender, instance, created, **kwargs):
    audit(instance, "request.created" if created else "request.updated")

def deleted(sender, instance, **kwargs):
    audit(instance, "request.deleted")

class MaintenanceConfig(AppConfig):
    name = "maintenance"
    def ready(self):
        model = self.get_model("MaintenanceRequest")
        post_save.connect(saved, sender=model)
        post_delete.connect(deleted, sender=model)
