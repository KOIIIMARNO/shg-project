from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Failover Controller")

ISOLATED_IPS = set()

@app.get("/health")
def health():
    return {"status": "OK", "service": "failover-controller"}

@app.post("/isolate")
def isolate_source(data: dict):
    ip = data.get("ip")
    if ip:
        ISOLATED_IPS.add(ip)
        print(f"[FAILOVER] Isolated IP: {ip}")
        # В реальности: iptables, BGP withdraw, etc.
    return {"isolated": ip}