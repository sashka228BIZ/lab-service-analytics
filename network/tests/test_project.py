import pytest
from fastapi.testclient import TestClient
from core import Equipment, MaintenanceRequest, MaintenanceService
from api_service.app import app, event

@pytest.fixture
def device():
    return Equipment("A1","Принтер","FDM","Мастерская",2024)

def test_create(device):
    assert MaintenanceRequest(1,device,"Шум").status == "new"

def test_empty(device):
    with pytest.raises(ValueError):
        MaintenanceRequest(1,device," ")

def test_search(device):
    service = MaintenanceService()
    r = MaintenanceRequest(1,device,"Шум")
    service.add_request(r)
    assert service.get_request(1) is r

def test_flow(device):
    r = MaintenanceRequest(1,device,"Шум")
    r.start()
    r.complete()
    assert r.status == "completed"

def test_cancelled(device):
    r = MaintenanceRequest(1,device,"Шум")
    r.cancel()
    with pytest.raises(ValueError):
        r.complete()

def test_health():
    assert TestClient(app).get("/health").json() == {"status":"ok"}

def test_event():
    assert event(12) == {"event_type":"request.created","request_id":12}

def test_api(tmp_path,monkeypatch):
    monkeypatch.setenv("REQUESTS_DB",str(tmp_path/"db"))
    client = TestClient(app)
    assert client.post("/requests",json={"equipment_id":1,"description":" ","priority":"bad"}).status_code == 422
    response = client.post("/requests",json={"equipment_id":1,"description":"Шум"})
    assert response.status_code == 201
    assert client.get("/requests/1").json()["description"] == "Шум"
    assert client.get("/requests/19").status_code == 404
