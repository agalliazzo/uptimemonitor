import os
import time
import requests
import socket

SERVICE_ID = os.getenv("SERVICE_ID")
HOSTNAME = os.getenv("HOSTNAME")
PORT = int(os.getenv("PORT", 3306))
REFRESH = int(os.getenv("REFRESH", 60))
TIMEOUT = int(os.getenv("TIMEOUT", 5))
API_URL = os.getenv("API_URL")

def check_mysql(host, port, timeout):
    try:
        start_time = time.time()
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        latency = (time.time() - start_time) * 1000
        return 1, latency
    except Exception:
        return 0, 0

def run():
    print(f"Starting MySQL worker for service {SERVICE_ID} ({HOSTNAME}:{PORT})")
    while True:
        status, latency = check_mysql(HOSTNAME, PORT, TIMEOUT)
        payload = { "service_id": int(SERVICE_ID), "status": status, "latency": latency }
        try:
            requests.post(API_URL, json=payload, timeout=5)
        except Exception as e:
            print(f"Error sending check: {e}")
        time.sleep(REFRESH)

if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
