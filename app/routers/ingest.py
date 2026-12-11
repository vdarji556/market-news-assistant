import httpx

from fastapi import APIRouter, HTTPException

from app.schemas import IngestRequest, IngestResponse
from app.services.ingestion import ingest_news


router = APIRouter()


@router.post(
    "/ingest",
    response_model=IngestResponse
)
def ingest(request: IngestRequest):

    try:

        return ingest_news(
            request.feed_url
        )

    except (httpx.HTTPError, RuntimeError, ValueError) as error:

        raise HTTPException(
            status_code=502,
            detail="News feed ingestion failed"
        ) from error