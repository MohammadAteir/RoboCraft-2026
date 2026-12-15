
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_PATH = os.getenv("TITAN_DB", str(BASE_DIR / "titan.db"))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
DATA_MODE = os.getenv("DATA_MODE", "mock").strip()

app = Flask(__name__, static_folder=str(BASE_DIR / "dashboard"), static_url_path="")
CORS(app)


def db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            heart_rate INTEGER,
            spo2 INTEGER,
            glucose INTEGER,
            temperature REAL,
            source TEXT DEFAULT 'mock',
            created_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            level TEXT NOT NULL,
            message TEXT NOT NULL,
            reading_id INTEGER,
            resolved INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(reading_id) REFERENCES readings(id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER,
            condition TEXT,
            phone TEXT,
            lat REAL,
            lng REAL
        )
        """
    )
    # seed mock patient
    cur.execute("SELECT COUNT(*) as c FROM patients")
    if cur.fetchone()["c"] == 0:
        cur.executemany(
            "INSERT INTO patients (id,name,age,condition,phone,lat,lng) VALUES (?,?,?,?,?,?,?)",
            [
                ("p1", "مريض تجريبي 1", 45, "سكري نوع 2", "+962700000001", 31.9539, 35.9106),
                ("p2", "مريض تجريبي 2", 62, "سكري نوع 1", "+962700000002", 31.9850, 35.8980),
            ],
        )
    conn.commit()
    conn.close()


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def evaluate_reading(r):
    """Return (level, message) or (None, None). Thresholds are demo defaults."""
    alerts = []
    hr = r.get("heart_rate")
    spo2 = r.get("spo2")
    glucose = r.get("glucose")
    temp = r.get("temperature")

    if glucose is not None:
        if glucose < 70:
            alerts.append(("critical", f"انخفاض خطر في سكر الدم: {glucose} mg/dL"))
        elif glucose > 250:
            alerts.append(("critical", f"ارتفاع خطر في سكر الدم: {glucose} mg/dL"))
        elif glucose > 180:
            alerts.append(("warning", f"ارتفاع سكر الدم: {glucose} mg/dL"))
    if spo2 is not None and spo2 < 92:
        alerts.append(("critical", f"انخفاض تشبع الأكسجين: {spo2}%"))
    if hr is not None and (hr < 50 or hr > 120):
        alerts.append(("warning", f"نبض غير طبيعي: {hr} bpm"))
    if temp is not None and temp >= 38.5:
        alerts.append(("warning", f"ارتفاع حرارة: {temp} C"))
    return alerts


def send_telegram(text):
    if not (TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID):
        return {"sent": False, "reason": "telegram not configured"}
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        resp = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=10)
        return {"sent": resp.ok, "status_code": resp.status_code, "body": resp.text[:300]}
    except Exception as e:
        return {"sent": False, "reason": f"telegram request failed: {e}"}


def notify_telegram_for_alert(alert, reading):
    text = f"[TITAN][{alert['level'].upper()}] {alert['patient_id']}: {alert['message']}"
    return send_telegram(text)


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "service": "TITAN", "mode": DATA_MODE, "time": now_iso()})


@app.get("/api/patients")
def list_patients():
    conn = db()
    rows = conn.execute("SELECT * FROM patients ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.get("/api/readings")
def list_readings():
    patient_id = request.args.get("patient_id")
    limit = min(int(request.args.get("limit", 50)), 500)
    conn = db()
    if patient_id:
        rows = conn.execute(
            "SELECT * FROM readings WHERE patient_id=? ORDER BY id DESC LIMIT ?",
            (patient_id, limit),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM readings ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.get("/api/alerts")
def list_alerts():
    limit = min(int(request.args.get("limit", 50)), 500)
    conn = db()
    rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.post("/api/readings")
def create_reading():
    """
    Accepts a reading from simulator or real device (ESP32).
    Expected JSON: {patient_id, heart_rate, spo2, glucose, temperature, source}
    """
    data = request.get_json(force=True) or {}
    patient_id = data.get("patient_id", "p1")
    reading = {
        "patient_id": patient_id,
        "heart_rate": data.get("heart_rate"),
        "spo2": data.get("spo2"),
        "glucose": data.get("glucose"),
        "temperature": data.get("temperature"),
        "source": data.get("source", "mock"),
        "created_at": now_iso(),
    }
    conn = db()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO readings (patient_id,heart_rate,spo2,glucose,temperature,source,created_at)
           VALUES (:patient_id,:heart_rate,:spo2,:glucose,:temperature,:source,:created_at)""",
        reading,
    )
    reading_id = cur.lastrowid
    reading["id"] = reading_id

    alerts = evaluate_reading(reading)
    created_alerts = []
    for level, message in alerts:
        cur.execute(
            """INSERT INTO alerts (patient_id,level,message,reading_id,created_at)
               VALUES (?,?,?,?,?)""",
            (patient_id, level, message, reading_id, reading["created_at"]),
        )
        alert_id = cur.lastrowid
        alert = {
            "id": alert_id,
            "patient_id": patient_id,
            "level": level,
            "message": message,
            "reading_id": reading_id,
            "created_at": reading["created_at"],
        }
        created_alerts.append(alert)

        # Notify channel (best-effort)
        alert["telegram"] = notify_telegram_for_alert(alert, reading)

    conn.commit()
    conn.close()
    return jsonify({"ok": True, "reading": reading, "alerts": created_alerts}), 201


@app.post("/api/alerts/test")
def test_alert():
    """Manually trigger a test alert (useful to test Telegram wiring)."""
    payload = {
        "patient_id": request.json.get("patient_id", "p1") if request.is_json else "p1",
        "heart_rate": 130,
        "spo2": 88,
        "glucose": 55,
        "temperature": 37.0,
        "source": "manual-test",
    }
    with app.test_client() as c:
        # reuse logic by inserting directly
        pass
    # direct insert
    conn = db()
    cur = conn.cursor()
    payload["created_at"] = now_iso()
    cur.execute(
        """INSERT INTO readings (patient_id,heart_rate,spo2,glucose,temperature,source,created_at)
           VALUES (:patient_id,:heart_rate,:spo2,:glucose,:temperature,:source,:created_at)""",
        payload,
    )
    rid = cur.lastrowid
    payload["id"] = rid
    alerts = evaluate_reading(payload)
    out = []
    for level, message in alerts:
        cur.execute(
            "INSERT INTO alerts (patient_id,level,message,reading_id,created_at) VALUES (?,?,?,?,?)",
            (payload["patient_id"], level, message, rid, payload["created_at"]),
        )
        aid = cur.lastrowid
        alert = {"id": aid, "patient_id": payload["patient_id"], "level": level, "message": message, "reading_id": rid, "created_at": payload["created_at"]}
        alert["telegram"] = notify_telegram_for_alert(alert, payload)
        out.append(alert)
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "reading": payload, "alerts": out})


@app.get("/api/stats")
def stats():
    conn = db()
    total_readings = conn.execute("SELECT COUNT(*) c FROM readings").fetchone()["c"]
    total_alerts = conn.execute("SELECT COUNT(*) c FROM alerts").fetchone()["c"]
    critical = conn.execute("SELECT COUNT(*) c FROM alerts WHERE level='critical'").fetchone()["c"]
    latest = conn.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return jsonify({
        "total_readings": total_readings,
        "total_alerts": total_alerts,
        "critical_alerts": critical,
        "latest_reading": dict(latest) if latest else None,
        "mode": DATA_MODE,
    })


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    init_db()
    host = os.getenv("TITAN_HOST", "127.0.0.1")
    port = int(os.getenv("TITAN_PORT", "5000"))
    print(f"TITAN backend running on http://{host}:{port} (mode={DATA_MODE})")
    app.run(host=host, port=port, debug=False)
