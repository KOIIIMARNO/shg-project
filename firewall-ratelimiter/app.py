from fastapi import FastAPI, Request, HTTPException
from collections import defaultdict
import time
from prometheus_client import Counter, generate_latest
from starlette.responses import Response

app = FastAPI(title="Firewall & Rate-Limiter")

# In-memory storage (в продакшене — Redis)
request_counts = defaultdict(lambda: {"count": 0, "reset": time.time() + 60})
RATE_LIMIT = 10  # 10 запросов в минуту

BLOCKED_IPS = set()
BLOCK_COUNTER = Counter("shg_blocked_ips_total", "Total blocked IPs")

@app.get("/health")
def health():
    return {"status": "OK", "service": "firewall-ratelimiter"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain")

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    ip = request.client.host
    if ip in BLOCKED_IPS:
        raise HTTPException(status_code=429, detail="IP blocked")

    now = time.time()
    entry = request_counts[ip]
    if now > entry["reset"]:
        entry["count"] = 0
        entry["reset"] = now + 60

    entry["count"] += 1
    if entry["count"] > RATE_LIMIT:
        BLOCKED_IPS.add(ip)
        BLOCK_COUNTER.inc()
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    response = await call_next(request)
    return response