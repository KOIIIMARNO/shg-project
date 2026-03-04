from fastapi import FastAPI
from pydantic import BaseModel
import hashlib
from prometheus_client import Counter, generate_latest
from starlette.responses import Response

app = FastAPI(title="Integrity Monitor")

# Простой "эталонный реестр"
ETALON_HASHES = {
    "/etc/hypervisor/config.yaml": "a1b2c3...",  # замени на реальный хеш
    "/opt/vm/image.qcow2": "d4e5f6..."
}

INTEGRITY_CHECKS = Counter("shg_integrity_checks_total", "Total integrity checks")

class VerifyRequest(BaseModel):
    artifacts: list[str]

@app.get("/health")
def health():
    return {"status": "OK", "service": "integrity-monitor"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain")

@app.post("/verify")
def verify_artifacts(req: VerifyRequest):
    INTEGRITY_CHECKS.inc()
    for path in req.artifacts:
        # Имитация: читаем файл → хеш → сравниваем
        # В реальности: нужно читать файл с гипервизора (через NFS/API)
        current_hash = "a1b2c3..."  # заглушка
        if ETALON_HASHES.get(path) != current_hash:
            return {"is_ok": False, "failed_artifact": path}
    return {"is_ok": True}