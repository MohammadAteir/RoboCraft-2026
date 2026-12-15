
"""
TITAN mock data simulator.
Sends fake vitals to the backend every N seconds.
This simulates an ESP32/sensor device so you can demo the system without hardware.

Usage:
  python simulator/simulate.py
  python simulator/simulate.py --once          # send one reading
  python simulator/simulate.py --danger         # send an abnormal reading (to test alerts)
"""
import argparse
import os
import random
import time

import requests
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

API = f"http://{os.getenv('TITAN_HOST','127.0.0.1')}:{os.getenv('TITAN_PORT','5000')}"


def normal_reading(patient_id="p1"):
    return {
        "patient_id": patient_id,
        "heart_rate": random.randint(68, 95),
        "spo2": random.randint(95, 99),
        "glucose": random.randint(90, 140),
        "temperature": round(random.uniform(36.4, 37.2), 1),
        "source": "mock-simulator",
    }


def danger_reading(patient_id="p1"):
    # pick one or more abnormal values
    kind = random.choice(["hypo", "hyper", "spo2", "hr"])
    r = normal_reading(patient_id)
    if kind == "hypo":
        r["glucose"] = random.randint(45, 65)
    elif kind == "hyper":
        r["glucose"] = random.randint(260, 350)
    elif kind == "spo2":
        r["spo2"] = random.randint(82, 90)
    elif kind == "hr":
        r["heart_rate"] = random.randint(130, 160)
    r["source"] = "mock-simulator-danger"
    return r


def send(reading):
    resp = requests.post(f"{API}/api/readings", json=reading, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    print("SENT:", reading)
    if data.get("alerts"):
        for a in data["alerts"]:
            print(f"  -> ALERT [{a['level']}]: {a['message']}")
    else:
        print("  -> no alerts")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--danger", action="store_true")
    parser.add_argument("--interval", type=int, default=10, help="seconds between readings")
    parser.add_argument("--patient", default="p1")
    args = parser.parse_args()

    print(f"TITAN simulator -> {API}")
    print("Press Ctrl+C to stop.\n")

    while True:
        reading = danger_reading(args.patient) if args.danger else normal_reading(args.patient)
        # occasionally inject a danger reading in normal mode
        if not args.danger and random.random() < 0.15:
            reading = danger_reading(args.patient)
            print("(injected abnormal reading for demo)")
        try:
            send(reading)
        except Exception as e:
            print("ERROR sending reading:", e)
            print("Is the backend running? (python backend/app.py)")
        if args.once:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
