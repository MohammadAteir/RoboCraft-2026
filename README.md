# TITAN 🚨
### Smart AI Agent for Emergency Health Monitoring

**Competition:** RoboCraft 2.0.0 – Phase 2  
**Team:** TITAN  
**Team ID:** RC2-7GX72TQ1  
**Track:** Emergency Response & Crisis Management

---

![TITAN Dashboard](dashboard.png)

## 📌 About the Project

TITAN is an intelligent health-monitoring and emergency-response system designed to monitor patient health readings, detect potentially dangerous conditions, and initiate a controlled human-supervised alert process.

The system receives health readings, analyzes them, stores the data, and generates alerts when abnormal conditions are detected.

**Important:** This is an experimental prototype that currently uses simulated (mock) health data. It is not a certified medical device.

## ✨ Key Features

- **Health Monitoring:** Tracks heart rate, SpO2, glucose, and temperature readings.
- **Automated Analysis:** Evaluates incoming readings and detects abnormal values.
- **Emergency Alerts:** Generates alerts when potentially dangerous conditions are detected.
- **Dashboard:** Provides an Arabic web interface for viewing readings and alerts.
- **Data Simulation:** Includes a simulator for testing the system without physical medical devices.
- **Telegram Integration (Optional):** Sends notifications through a Telegram bot.
- **Database Storage:** Stores patient readings and alerts using SQLite.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python / Flask |
| Database | SQLite |
| Frontend | HTML / CSS / JavaScript |
| Hardware | ESP32 |
| Heart Rate Sensor | MAX30102 |
| Data Simulation | Python |
| Notifications | Telegram Bot API |

## 📂 Project Structure

```text
TITAN/
│
├── backend/
│   └── app.py
│
├── dashboard/
│   └── index.html
│
├── simulator/
│   └── simulate.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Getting Started

Follow these instructions to run TITAN locally.

### 1. Clone the Repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd TITAN
```

### 2. Create a Virtual Environment (Recommended)

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory.

Copy the contents of `.env.example` and configure your settings.

Example:

```env
DATA_MODE=mock
TITAN_HOST=127.0.0.1

TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

Keep your actual `.env` file private. Never upload API tokens or passwords to GitHub.

### 5. Start the Backend Server

Open the first terminal and run:

```bash
python backend/app.py
```

Expected output:

```text
TITAN backend running on http://127.0.0.1:5000 (mode=mock)
```

### 6. Open the Dashboard

Open your browser and visit:

http://127.0.0.1:5000

The TITAN dashboard should now be accessible.

### 7. Start the Data Simulator

Open a second terminal, activate the virtual environment, and run:

```bash
python simulator/simulate.py
```

The simulator sends mock health readings approximately every 10 seconds, including occasional abnormal readings for testing.

## 🧪 Testing the System

You can test emergency alerts in two ways.

**Option 1: Dashboard**

Click the **Send Test Alert** button in the dashboard.

**Option 2: Terminal**

```bash
python simulator/simulate.py --once --danger
```

This sends a simulated dangerous reading to test the alert mechanism.

## 📲 Optional: Telegram Notifications

TITAN supports optional Telegram notifications.

To enable them:

1. Open Telegram and contact [@BotFather](https://t.me/BotFather).
2. Create a bot and obtain its API token.
3. Obtain your Telegram Chat ID.
4. Add both values to your local `.env` file:

```env
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_CHAT_ID
```

5. Restart the backend server.

If Telegram credentials are not configured, the system can still operate using its dashboard and internal alerts.

## 🔌 Hardware Integration

The current prototype uses simulated health readings.

The backend also provides an API endpoint for receiving readings from external devices.

### API Endpoint

```http
POST /api/readings
```

Example JSON payload:

```json
{
  "patient_id": "p1",
  "heart_rate": 92,
  "spo2": 97,
  "glucose": 110,
  "temperature": 36.8,
  "source": "esp32"
}
```

To allow devices on the same local network to connect, configure:

```env
DATA_MODE=real
TITAN_HOST=0.0.0.0
```

Restart the backend after changing the configuration.

**Hardware Note:** The MAX30102 sensor is generally used to measure heart rate and SpO2. It does not directly measure blood glucose. Glucose readings must come from another compatible source or manual input.

## 🔗 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check server status |
| GET | `/api/readings` | Retrieve health readings |
| GET | `/api/alerts` | Retrieve generated alerts |
| POST | `/api/readings` | Submit a new health reading |
| POST | `/api/alerts/test` | Trigger a test alert |

## 🔐 Safety & Privacy

- The project uses simulated data for development and testing.
- No real patient medical records are included.
- The system does not automatically contact emergency services.
- The prototype does not replace professional medical evaluation.
- API credentials must be stored in environment variables, not in the public repository.

## ⚠️ Current Limitations

- Glucose and blood pressure monitoring are not currently connected to certified physical medical devices.
- Most health readings are generated by a software simulator.
- The MAX30102 is used for hardware connectivity and heart rate/SpO2 experimentation.
- Clinical validation has not been performed.
- The project is currently intended as an experimental prototype.

## 👥 Team TITAN

**Competition:** RoboCraft 2.0.0  
**Phase:** 2  
**Team ID:** RC2-7GX72TQ1

---

*Building smarter emergency-response solutions through technology and AI.* 🚀