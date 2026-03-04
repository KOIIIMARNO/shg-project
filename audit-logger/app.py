# audit-logger/app.py
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any
import json
from datetime import datetime

app = FastAPI(title="Audit Logger")

LOGS = []

class LogEvent(BaseModel):
    event: str
    data: Dict[str, Any] = {}  # вместо **kwargs — используем словарь

@app.get("/health")
def health():
    return {"status": "OK", "service": "audit-logger"}

@app.post("/log")
def log_event(event: LogEvent):
    record = {
        "timestamp": datetime.utcnow().isoformat(),
        "event": event.event,
        **event.data
    }
    LOGS.append(record)
    print(f"[AUDIT] {json.dumps(record)}")
    return {"logged": True}