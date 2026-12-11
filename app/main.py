from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db, get_db

from app.routers.ingest import (
    router as ingest_router
)

from app.routers.companies import (
    router as companies_router
)

from app.routers.chat import (
    router as chat_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    yield


app = FastAPI(

    title="Market News Assistant",

    version="1.0.0",

    lifespan=lifespan
)


app.include_router(ingest_router)

app.include_router(companies_router)

app.include_router(chat_router)


@app.get("/")
def home():

    return {

        "message": "Market News Assistant API",

        "status": "running"
    }


@app.post("/reset")
def reset():

    with get_db() as db:

        db.execute(
            "DELETE FROM article_companies"
        )

        db.execute(
            "DELETE FROM articles"
        )

        db.execute(
            "DELETE FROM companies"
        )

        db.execute(
            "DELETE FROM chat_sessions"
        )

        db.execute(
            "DELETE FROM deleted_companies"
        )

    return {
        "status": "ok"
    }