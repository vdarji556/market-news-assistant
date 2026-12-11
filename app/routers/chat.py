from fastapi import APIRouter

from app.schemas import (
    ChatRequest,
    ChatResponse
)

from app.services.chat_service import process_chat


router = APIRouter(
    tags=["Chat"]
)


@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    return process_chat(

        request.session_id,

        request.message
    )