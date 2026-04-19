import os
import time
import socket
import requests

SERVICE_ID = os.getenv("SERVICE_ID")
HOSTNAME = os.getenv("HOSTNAME")
PORT = int(os.getenv("PORT", 80))
REFRESH = int(os.getenv("REFRESH", 60))
TIMEOUT = int(os.getenv("TIMEOUT", 5))
API_URL = os.getenv("API_URL")

def check_ping(host, port, timeout):
    try:
        start_time = time.time()
        socket.setdefaulttimeout(timeout)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        s.close()
        latency = (time.time() - start_time) * 1000
        return 1, latency
    except Exception:
        return 0, 0

def run():
    print(f"Starting worker for service {SERVICE_ID} ({HOSTNAME}:{PORT})")
    while True:
        status, latency = check_ping(HOSTNAME, PORT, TIMEOUT)
        payload = {
            "service_id": int(SERVICE_ID),
            "status": status,
            "latency": latency
        }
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
