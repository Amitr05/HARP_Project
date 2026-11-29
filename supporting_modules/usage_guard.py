"""Usage guard: refuses to make an API call once a self-imposed cap is reached.

Every network attempt (including failed ones, which Google counts too) is written to
logs/usage_ledger.jsonl BEFORE the call. The ledger persists, so a restart cannot reset
the count. Cache hits are free and are not counted.

Caps are deliberately below the documented/observed limits; see usage_limits.md.
"""
import json
import os
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(ROOT, "logs", "usage_ledger.jsonl")
PACIFIC = ZoneInfo("America/Los_Angeles")   # Gemini RPD quotas reset at midnight Pacific
_lock = threading.Lock()

# ---- caps (keep in sync with usage_limits.md) -------------------------------
CAPS = {
    # Jev: credits do not reset and no tokens remain, so this is a LIFETIME cap.
    "jev":                   {"period": "lifetime", "max": 10},
    # Gemini free tier (reports, Sep-Oct 2026): 3.x Flash ~20 RPD, 3.x Flash-Lite ~500 RPD.
    "gemini:gemini-3.8-flash":      {"period": "day", "max": 15},
    "gemini:gemini-3.1-flash-lite": {"period": "day", "max": 300},
}
# Minimum seconds between requests, to stay under the per-minute limits (Flash ~5 RPM).
MIN_GAP_S = {
    "gemini:gemini-3.8-flash": 15.0,      # 4 RPM
    "gemini:gemini-3.1-flash-lite": 5.0,  # 12 RPM
    "jev": 0.0,
}


class QuotaExceeded(RuntimeError):
    """Raised instead of making a call that would pass the cap."""


def _pacific_day() -> str:
    return datetime.now(PACIFIC).date().isoformat()


def _read_ledger():
    if not os.path.exists(LEDGER):
        return []
    rows = []
    with open(LEDGER) as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def used(key: str) -> int:
    """Attempts already made for this cap key within its period."""
    cap = CAPS[key]
    today = _pacific_day()
    n = 0
    for r in _read_ledger():
        if r.get("key") != key or r.get("status") != "reserved":
            continue          # count each attempt once (its reserve line), not its outcome line
        if cap["period"] == "lifetime" or r.get("day_pt") == today:
            n += 1
    return n


def remaining(key: str) -> int:
    return max(0, CAPS[key]["max"] - used(key))


def reserve(key: str, note: str = ""):
    """Check the cap and write a ledger line BEFORE the call. Raises QuotaExceeded."""
    if key not in CAPS:
        raise QuotaExceeded(f"no cap defined for {key!r}; refusing to call")
    with _lock:
        if used(key) >= CAPS[key]["max"]:
            raise QuotaExceeded(
                f"{key}: self-imposed cap of {CAPS[key]['max']} "
                f"per {CAPS[key]['period']} reached. Not calling. See usage_limits.md.")
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"ts": datetime.now(PACIFIC).isoformat(timespec="seconds"),
                                "key": key, "day_pt": _pacific_day(),
                                "status": "reserved", "note": note}) + "\n")


def close(key: str, status: str, note: str = ""):
    """Record the outcome of a reserved attempt (kept for audit; does not free the cap)."""
    with _lock:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"ts": datetime.now(PACIFIC).isoformat(timespec="seconds"),
                                "key": key, "day_pt": _pacific_day(),
                                "status": status, "note": note}) + "\n")


def status_report() -> str:
    lines = []
    for k, cap in CAPS.items():
        lines.append(f"{k:32s} used {used(k):4d} / {cap['max']:<4d} per {cap['period']}"
                     f"  (remaining {remaining(k)})")
    return "\n".join(lines)
