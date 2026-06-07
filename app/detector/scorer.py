import redis
import time
from config import REDIS_HOST, REDIS_PORT

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

WEIGHTS = {
    "device_change": 40,
    "velocity": 30,
    "geo_delta": 25,
    "auth_failure_burst": 20,
}

def score_event(phone: str, event: dict) -> tuple[int, list[str]]:
    score = 0
    reasons = []

    # 1. device fingerprint
    stored_fp = r.get(f"fp:{phone}")
    current_fp = event.get("device_fingerprint", "unknown")
    if stored_fp and stored_fp != current_fp:
        score += WEIGHTS["device_change"]
        reasons.append(f"device changed ({stored_fp} -> {current_fp})")
    r.set(f"fp:{phone}", current_fp, ex=86400)

    # 2. velocity (sliding window last 60s)
    now = time.time()
    vel_key = f"vel:{phone}"
    r.zadd(vel_key, {str(now): now})
    r.zremrangebyscore(vel_key, 0, now - 60)
    r.expire(vel_key, 300)
    count = r.zcard(vel_key)
    if count > 3:
        score += WEIGHTS["velocity"]
        reasons.append(f"velocity spike ({count} events in 60s)")

    # 3. geo delta
    stored_region = r.get(f"geo:{phone}")
    current_region = event.get("region", "unknown")
    if stored_region and stored_region != current_region:
        score += WEIGHTS["geo_delta"]
        reasons.append(f"region changed ({stored_region} -> {current_region})")
    r.set(f"geo:{phone}", current_region, ex=3600)

    # 4. auth failure burst
    fails = int(r.get(f"fails:{phone}") or 0)
    if event.get("status") == "failed":
        r.incr(f"fails:{phone}")
        r.expire(f"fails:{phone}", 300)
        if fails >= 3:
            score += WEIGHTS["auth_failure_burst"]
            reasons.append(f"auth failure burst ({fails} failures)")
    else:
        r.delete(f"fails:{phone}")

    return score, reasons
