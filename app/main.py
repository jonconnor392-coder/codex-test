from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from .review_service import complete_review, get_due_reviews, seed_review_item

app = FastAPI(title="Serbian Learning Bot API")


class SeedRequest(BaseModel):
    user_key: str
    item_type: str = "lesson"
    item_id: int


class DueRequest(BaseModel):
    user_key: str


class CompleteRequest(BaseModel):
    user_key: str
    review_id: int
    quality: int


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/reviews/seed")
async def reviews_seed(payload: SeedRequest) -> dict[str, int]:
    review_id = seed_review_item(
        user_key=payload.user_key,
        item_type=payload.item_type,
        item_id=payload.item_id,
    )
    return {"review_id": review_id}


@app.post("/reviews/due")
async def reviews_due(payload: DueRequest) -> dict[str, object]:
    due = get_due_reviews(user_key=payload.user_key)
    return {
        "count": len(due),
        "items": [d.__dict__ for d in due],
    }


@app.post("/reviews/complete")
async def reviews_complete(payload: CompleteRequest) -> dict[str, object]:
    if payload.quality < 0 or payload.quality > 5:
        return {"status": "error", "message": "quality must be between 0 and 5"}

    result = complete_review(
        user_key=payload.user_key,
        review_id=payload.review_id,
        quality=payload.quality,
    )
    if result is None:
        return {"status": "error", "message": "review not found"}

    return {"status": "ok", "result": result}
