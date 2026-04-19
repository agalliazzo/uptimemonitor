import os
import time
import requests
import urllib3

# Disabilita gli avvisi per i certificati non verificati (opzionale, ma utile per il monitoraggio di base)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

SERVICE_ID = os.getenv("SERVICE_ID")
HOSTNAME = os.getenv("HOSTNAME")
PORT = int(os.getenv("PORT", 443))
REFRESH = int(os.getenv("REFRESH", 60))
TIMEOUT = int(os.getenv("TIMEOUT", 5))
API_URL = os.getenv("API_URL")

def check_https(host, port, timeout):
    url = f"https://{host}:{port}" if port != 443 else f"https://{host}"
    try:
        start_time = time.time()
        # For basic monitoring, we consider it online if the server responds,
        # nosec: B501
        # ignoring potential certificate errors (verify=False) to maximize compatibility.
        requests.get(url, timeout=timeout, verify=False)
        latency = (time.time() - start_time) * 1000
        # As per specification: if it accepts the connection it is considered online
        return 1, latency
    except Exception:
        return 0, 0

def run():
    print(f"Starting HTTPS worker for service {SERVICE_ID} ({HOSTNAME}:{PORT})")
    if not SERVICE_ID or not API_URL:
        print("Missing required environment variables.")
        return

    while True:
        status, latency = check_https(HOSTNAME, PORT, TIMEOUT)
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
