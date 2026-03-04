# test_proxy.py
import httpx

def test_successful_command():
    """Тест: успешная команда с валидным артефактом"""
    try:
        print("✅ Отправка УСПЕШНОЙ команды...")
        with httpx.Client(
            cert=("certs/client.crt", "certs/client.key"),
            verify="certs/ca.crt"
        ) as client:
            resp = client.post(
                "https://localhost:8000/command",
                json={
                    "action": "deploy_vm",
                    "artifacts": ["/opt/vm/image.qcow2"]  # ← должен быть в ETALON_HASHES
                }
            )
        print("Статус:", resp.status_code)
        print("Ответ:", resp.json())
    except Exception as e:
        print("❌ Ошибка:", e)

def test_integrity_violation():
    """Тест: нарушение целостности"""
    try:
        print("❌ Отправка команды с НАРУШЕНИЕМ целостности...")
        with httpx.Client(
            cert=("certs/client.crt", "certs/client.key"),
            verify="certs/ca.crt"
        ) as client:
            resp = client.post(
                "https://localhost:8000/command",
                json={
                    "action": "deploy_vm",
                    "artifacts": ["/malicious/file.bin"]  # ← нет в ETALON_HASHES
                }
            )
        print("Статус:", resp.status_code)
        print("Ответ:", resp.text)
    except Exception as e:
        print("❌ Ошибка:", e)

if __name__ == "__main__":
    test_successful_command()
    test_integrity_violation()