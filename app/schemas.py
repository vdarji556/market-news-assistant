from pydantic import BaseModel, Field


class IngestRequest(BaseModel):

    feed_url: str = "http://localhost:9000"


class ChatRequest(BaseModel):

    session_id: str = Field(min_length=1)

    message: str = Field(min_length=1)


class IngestResponse(BaseModel):

    stored: int

    rejected: list[str]


class ChatResponse(BaseModel):

    intent: str

    tickers: list[str]

    reply: str

    article_ids: list[str]

    needs_confirmation: bool = False