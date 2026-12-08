import json
import os
import sqlite3
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="Заявки Аэроквантума")
QUEUE = "maintenance_requests"
URL = os.getenv("AMQP_URL","amqp://guest:guest@localhost/")
class RequestCreate(BaseModel):
    equipment_id: int = Field(gt=0)
    description: str
    priority: Literal["low","medium","high","critical"] = "medium"

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        if not value.strip():
            raise ValueError("Введите описание")
        return value.strip()

def database():
    db = sqlite3.connect(os.getenv("REQUESTS_DB","requests.sqlite3"))
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, equipment_id INTEGER, description TEXT, priority TEXT, sent INTEGER DEFAULT 0)")
    return db

def event(request_id):
    return {"event_type":"request.created","request_id":request_id}

async def flush():
    import aio_pika
    from contextlib import closing
    async with await aio_pika.connect_robust(URL,timeout=4) as connection:
        channel = await connection.channel()
        await channel.declare_queue(QUEUE,durable=True)
        with closing(database()) as db:
            for row in db.execute("SELECT id FROM requests WHERE sent=0 ORDER BY id").fetchall():
                message = aio_pika.Message(json.dumps(event(row["id"])).encode(),delivery_mode=aio_pika.DeliveryMode.PERSISTENT,message_id=str(row["id"]))
                await channel.default_exchange.publish(message,routing_key=QUEUE)
                db.execute("UPDATE requests SET sent=1 WHERE id=?", (row["id"],))
                db.commit()

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/requests")
def listing():
    from contextlib import closing
    with closing(database()) as db:
        return [dict(row) for row in db.execute("SELECT * FROM requests ORDER BY id")]

@app.get("/requests/{request_id}")
def get(request_id:int):
    from contextlib import closing
    with closing(database()) as db:
        row = db.execute("SELECT * FROM requests WHERE id=?", (request_id,)).fetchone()
    if row is None:
        raise HTTPException(404,"Заявка не найдена")
    return dict(row)

@app.post("/requests",status_code=201)
async def create(item:RequestCreate):
    from contextlib import closing
    with closing(database()) as db:
        number = db.execute("INSERT INTO requests(equipment_id,description,priority) VALUES(?,?,?)",(item.equipment_id,item.description,item.priority)).lastrowid
        db.commit()
    return get(number)
