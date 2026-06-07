from pydantic import BaseModel
from typing import Optional

class MPesaEvent(BaseModel):
    phone: str
    device_fingerprint: Optional[str] = "unknown"
    region: Optional[str] = "unknown"
    status: Optional[str] = "success"
    amount: Optional[float] = 0.0
    transaction_type: Optional[str] = "STK_PUSH"
