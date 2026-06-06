import requests
import time

BASE_URL = "http://127.0.0.1:5000/api"

print("--- VEHICLE SIMULATOR STARTING ---")
requests.post(f"{BASE_URL}/start_trip")

try:
    while True:
        # Every 10 seconds, simulate a harsh driving event (or shake your phone)
        time.sleep(10)
        print("Simulating Harsh Braking...")
        requests.post(f"{BASE_URL}/log_event")
except KeyboardInterrupt:
    print("Simulation Stopped.")