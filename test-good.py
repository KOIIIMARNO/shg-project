# test_success.py
import httpx

with httpx.Client(cert=("certs/client.crt", "certs/client.key"), verify="certs/ca.crt") as client:
    resp = client.post("https://localhost:8000/command", json={
        "action": "deploy_vm",
        "artifacts": ["/opt/vm/image.qcow2"]  # есть в ETALON_HASHES
    })
    print("✅ УСПЕХ!", resp.status_code, resp.json())