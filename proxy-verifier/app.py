# proxy-verifier/app.py
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import httpx
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import asyncio

app = FastAPI(title="Proxy / Verifier")

# === Метрики безопасности ===
MTLS_FAILURES = Counter("shg_auth_mtls_failures_total", "Failed mTLS authentications")
INTEGRITY_VIOLATIONS = Counter("shg_integrity_violations_total", "Integrity check failures")
COMMANDS_EXECUTED = Counter("shg_commands_executed_total", "Successfully executed commands")

class AdminCommand(BaseModel):
    action: str
    artifacts: list[str] = []

# === Вспомогательные функции ===
def verify_certificate(cert):
    return cert is not None

def has_permission(user: str, action: str) -> bool:
    return user == "admin@shg"

async def forward_to_hypervisor(command: AdminCommand):
    return {"status": "forwarded", "action": command.action}

# === Эндпоинты ===
@app.get("/health")
def health():
    return {"status": "OK", "service": "proxy-verifier"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/command")
async def handle_admin_request(request: Request, command: AdminCommand):
    # 1. Проверка mTLS
    client_cert = request.scope.get("client_cert")
    if not client_cert or not verify_certificate(client_cert):
        MTLS_FAILURES.inc()  # ← СЧЁТЧИК УВЕЛИЧЕН
        await log_event("AUTH_MTLS_FAILED", source=request.client.host)
        raise HTTPException(status_code=401, detail="mTLS authentication required")

    user = "admin@shg"  # упрощённо — извлекаем из CN сертификата

    if not has_permission(user, command.action):
        await log_event("AUTHZ_DENIED", user=user, command=command.action)
        raise HTTPException(status_code=403, detail="Access denied")

    # 2. Проверка целостности
    integrity_ok = True
    if command.artifacts:
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(
                    "http://integrity-monitor:8001/verify",
                    json={"artifacts": command.artifacts}
                )
                integrity_ok = resp.json().get("is_ok", False)
            except Exception:
                integrity_ok = False

        if not integrity_ok:
            INTEGRITY_VIOLATIONS.inc()  # ← СЧЁТЧИК УВЕЛИЧЕН
            await isolate_source(request.client.host)
            await log_event("INTEGRITY_VIOLATION", artifacts=command.artifacts)
            raise HTTPException(status_code=422, detail="Integrity check failed")

    # 3. Перенаправление гипервизору
    result = await forward_to_hypervisor(command)
    COMMANDS_EXECUTED.inc()  # ← СЧЁТЧИК УВЕЛИЧЕН
    await log_event("COMMAND_EXECUTED", user=user, status="SUCCESS")
    return result

# === Вспомогательные вызовы ===
async def log_event(event_type: str, **kwargs):
    async with httpx.AsyncClient() as client:
        try:
            await client.post("http://audit-logger:8003/log", json={"event": event_type, **kwargs})
        except:
            pass

async def isolate_source(ip: str):
    async with httpx.AsyncClient() as client:
        try:
            await client.post("http://failover-controller:8004/isolate", json={"ip": ip})
        except:
            pass