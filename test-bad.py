# test_violation.py
import httpx

with httpx.Client(cert=("certs/client.crt", "certs/client.key"), verify="certs/ca.crt") as client:
    resp = client.post("https://localhost:8000/command", json={
        "action": "deploy_vm",
        "artifacts": ["/malicious/file.bin"]  # нет в эталоне
    })
    print("❌", resp.status_code, resp.text)