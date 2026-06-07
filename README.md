# SIM Swap Detector

A real-time SIM swap detection engine built for the Kenyan M-Pesa ecosystem.
Monitors incoming transaction events and scores them against 4 detection signals.
High-risk events trigger instant desktop notifications via `notify-send`.

## Detection Signals

| Signal | Points | Trigger |
|---|---|---|
| Device fingerprint change | 40 | IMSI / User-Agent changed |
| Geo anomaly | 25 | Region changed since last event |
| Velocity spike | 30 | >3 events in 60 seconds |
| Auth failure burst | 20 | 3+ failed attempts in 5 minutes |

Risk threshold: **60 points = HIGH**

## Stack

- Python 3.12
- FastAPI + Uvicorn
- Redis (sliding window velocity checks)
- Rich (terminal output)
- notify-send (desktop alerts)

## Setup

```bash
python3 -m venv venv && source venv/bin/activate
pip install fastapi uvicorn redis python-dotenv rich requests
sudo service redis-server start
uvicorn app.main:app --reload
```

## Simulate an attack

```bash
python3 simulate.py
```

## WebhookPOST /webhook/mpesa
{
"phone": "254712345678",
"device_fingerprint": "samsung-galaxy-s23",
"region": "Nairobi",
"status": "success",
"amount": 5000,
"transaction_type": "STK_PUSH"
}
