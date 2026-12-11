from fastapi import APIRouter

from app.services.event_extractor import (
    build_timeline
)

from app.services.sentiment import (
    build_sentiment
)


router = APIRouter(
    prefix="/companies",
    tags=["Companies"]
)


@router.get("/{ticker}/timeline")
def company_timeline(ticker: str):

    return build_timeline(ticker)


@router.get("/{ticker}/sentiment")
def company_sentiment(ticker: str):

    return build_sentiment(ticker)