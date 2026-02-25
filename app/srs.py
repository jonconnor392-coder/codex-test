from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class SrsState:
    interval_days: int
    ease_factor: float
    due_at: datetime


def apply_sm2(quality: int, interval_days: int, ease_factor: float) -> SrsState:
    q = max(0, min(5, quality))

    if q < 3:
        next_interval = 1
    elif interval_days <= 1:
        next_interval = 1
    elif interval_days == 2:
        next_interval = 6
    else:
        next_interval = round(interval_days * ease_factor)

    next_ef = ease_factor + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    next_ef = max(1.3, min(2.5, next_ef))

    now = datetime.now(tz=timezone.utc)
    return SrsState(
        interval_days=next_interval,
        ease_factor=next_ef,
        due_at=now + timedelta(days=next_interval),
    )
