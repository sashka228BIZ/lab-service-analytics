"""Проверка задачи 25 на запущенном Docker Desktop."""
import json
import subprocess
import time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import URLError

def docker(*args):
    return subprocess.run(["docker","compose",*args],check=True,capture_output=True,encoding="utf8",errors="replace").stdout

def fetch(url,payload=None):
    data=json.dumps(payload).encode() if payload is not None else None
    with urlopen(Request(url,data=data,headers={"Content-Type":"application/json"}),timeout=5) as response:
        return json.load(response)

def main():
    print(docker("up","--build","-d"))
    for _ in range(90):
        try:
            fetch("http://127.0.0.1:8000/health"); fetch("http://127.0.0.1:8001/statistics/"); break
        except (URLError,TimeoutError,ConnectionError): time.sleep(2)
    else: raise RuntimeError("Сервисы не ответили. См. docker compose logs.")
    print(docker("exec","-T","django","python","manage.py","seed_demo"))
    audit_count = docker("exec","-T","mongo","mongosh","workshop","--quiet","--eval","db.audit_events.countDocuments({event_type:'request.created'})").strip()
    if int(audit_count.splitlines()[-1]) < 1:
        raise RuntimeError("В MongoDB отсутствует ожидаемая запись аудита")
    equipment=fetch("http://127.0.0.1:8001/api/equipment/")[0]
    row=fetch("http://127.0.0.1:8000/requests",dict(equipment_id=equipment["id"],description="Проверка передачи события",priority="high"))
    expected=f"Получено request.created, заявка №{row['id']}"
    for _ in range(60):
        if any(line.rstrip().endswith(expected) for line in docker("logs","--no-color","consumer").splitlines()):
            print(expected); break
        time.sleep(1)
    else: raise RuntimeError("Consumer не подтвердил получение события")
    tests = docker("exec","-T","fastapi","python","-m","pytest","-q")
    print(tests)
    evidence = Path(__file__).parent / "evidence"
    evidence.mkdir(exist_ok=True)
    (evidence/"compose_verified.json").write_text(json.dumps({"health": fetch("http://127.0.0.1:8000/health"), "request_id":row["id"], "received":expected,"audit_count":int(audit_count.splitlines()[-1]),"tests":tests},ensure_ascii=False,indent=2),encoding="utf-8")
    print(docker("ps"))
    print("Откройте /admin/ на порту 8001 и /docs на порту 8000.")

if __name__=="__main__": main()
