from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from .db import get_conn, init_db
from .srs import apply_sm2


@dataclass(frozen=True)
class DueReview:
    review_id: int
    user_key: str
    item_type: str
    item_id: int
    due_at: str
    interval_days: int
    ease_factor: float


def _utc_now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def seed_review_item(*, user_key: str, item_type: str, item_id: int) -> int:
    init_db()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO review_items(user_key, item_type, item_id, due_at, interval_days, ease_factor)
            VALUES (?, ?, ?, ?, 1, 2.5)
            ON CONFLICT(user_key, item_type, item_id) DO NOTHING
            """,
            (user_key, item_type, item_id, _utc_now_iso()),
        )
        row = conn.execute(
            "SELECT id FROM review_items WHERE user_key=? AND item_type=? AND item_id=?",
            (user_key, item_type, item_id),
        ).fetchone()
        return int(row["id"])


def get_due_reviews(*, user_key: str) -> list[DueReview]:
    init_db()
    now = _utc_now_iso()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, user_key, item_type, item_id, due_at, interval_days, ease_factor
            FROM review_items
            WHERE user_key=? AND due_at<=?
            ORDER BY due_at ASC
            """,
            (user_key, now),
        ).fetchall()

    return [
        DueReview(
            review_id=int(row["id"]),
            user_key=str(row["user_key"]),
            item_type=str(row["item_type"]),
            item_id=int(row["item_id"]),
            due_at=str(row["due_at"]),
            interval_days=int(row["interval_days"]),
            ease_factor=float(row["ease_factor"]),
        )
        for row in rows
    ]


def complete_review(*, user_key: str, review_id: int, quality: int) -> dict[str, str | int | float] | None:
    init_db()
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT id, item_type, item_id, interval_days, ease_factor
            FROM review_items
            WHERE id=? AND user_key=?
            """,
            (review_id, user_key),
        ).fetchone()
        if row is None:
            return None

        state = apply_sm2(
            quality=quality,
            interval_days=int(row["interval_days"]),
            ease_factor=float(row["ease_factor"]),
        )

        conn.execute(
            """
            UPDATE review_items
            SET interval_days=?, ease_factor=?, due_at=?
            WHERE id=?
            """,
            (state.interval_days, state.ease_factor, state.due_at.isoformat(), review_id),
        )
        conn.execute(
            """
            INSERT INTO review_history(user_key, review_item_id, quality, reviewed_at, next_due_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_key, review_id, quality, _utc_now_iso(), state.due_at.isoformat()),
        )

    return {
        "review_id": review_id,
        "item_type": str(row["item_type"]),
        "item_id": int(row["item_id"]),
        "quality": quality,
        "next_due_at": state.due_at.isoformat(),
        "interval_days": state.interval_days,
        "ease_factor": round(state.ease_factor, 4),
    }
