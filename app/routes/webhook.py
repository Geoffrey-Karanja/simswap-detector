from fastapi import APIRouter
from app.models.event import MPesaEvent
from app.detector.scorer import score_event
from app.alerts.notify import send_alert
from config import RISK_THRESHOLD
from rich.console import Console

console = Console()
router = APIRouter()

@router.post("/webhook/mpesa")
async def mpesa_webhook(event: MPesaEvent):
    data = event.model_dump()
    score, reasons = score_event(event.phone, data)

    risk_level = "LOW" if score < 40 else "MEDIUM" if score < RISK_THRESHOLD else "HIGH"
    color = "green" if risk_level == "LOW" else "yellow" if risk_level == "MEDIUM" else "red"

    console.print(f"[{color}][{risk_level}][/{color}] {event.phone} | score={score} | {reasons}")

    if score >= RISK_THRESHOLD:
        send_alert(event.phone, score, reasons)

    return {"phone": event.phone, "score": score, "risk": risk_level, "reasons": reasons}
