import json
import time
from datetime import datetime

import httpx

from app.config import (
    FEED_API_KEY,
    REQUEST_TIMEOUT,
    MAX_RETRIES
)

from app.database import get_db

from app.services.company_matcher import (
    rebuild_article_mappings
)


def fetch_data(client, url, params=None):

    for attempt in range(MAX_RETRIES):

        try:

            response = client.get(
                url,
                params=params
            )

            if response.status_code == 429:

                try:
                    delay = float(
                        response.headers.get("Retry-After", 1)
                    )
                except ValueError:
                    delay = 1

                time.sleep(max(0, delay))
                continue

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                raise ValueError("Invalid response format")

            return data

        except httpx.HTTPStatusError as error:

            if error.response.status_code < 500:
                raise

            if attempt == MAX_RETRIES - 1:
                raise

            time.sleep(2 ** attempt)

        except (httpx.RequestError, ValueError):

            if attempt == MAX_RETRIES - 1:
                raise

            time.sleep(2 ** attempt)

    raise RuntimeError("Maximum retries exceeded")


def validate_article(article):

    if not isinstance(article, dict):
        return False

    required_fields = [
        "id",
        "headline",
        "body",
        "published_at"
    ]

    for field in required_fields:

        value = article.get(field)

        if not isinstance(value, str):
            return False

        if not value.strip():
            return False

    try:

        datetime.fromisoformat(
            article["published_at"].replace("Z", "+00:00")
        )

    except (ValueError, TypeError):
        return False

    version = article.get("version", 1)

    if not isinstance(version, int):
        return False

    if article.get("status", "published") not in (
        "published", "withdrawn"
    ):
        return False

    return True


def save_companies(companies):

    with get_db() as db:

        for company in companies:

            db.execute(
                """
                INSERT INTO companies (
                    ticker,
                    name,
                    aliases
                )
                VALUES (?, ?, ?)

                ON CONFLICT(ticker)
                DO UPDATE SET
                    name = excluded.name,
                    aliases = excluded.aliases
                """,
                (
                    company["ticker"].upper(),
                    company["name"],
                    json.dumps(
                        company.get("aliases", [])
                    )
                )
            )


def save_article(article):

    with get_db() as db:

        cursor = db.execute(
            """
            INSERT INTO articles (
                id,
                version,
                status,
                headline,
                body,
                source,
                published_at
            )

            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(id)
            DO UPDATE SET

                version = excluded.version,
                status = excluded.status,
                headline = excluded.headline,
                body = excluded.body,
                source = excluded.source,
                published_at = excluded.published_at

            WHERE excluded.version > articles.version
            """,
            (
                article["id"],
                article.get("version", 1),
                article.get("status", "published"),
                article["headline"],
                article["body"],
                article.get("source", ""),
                article["published_at"]
            )
        )

        return cursor.rowcount > 0


def ingest_news(feed_url):

    feed_url = feed_url.rstrip("/")

    rejected = set()

    stored = 0

    headers = {
        "X-Api-Key": FEED_API_KEY
    }

    with httpx.Client(
        headers=headers,
        timeout=REQUEST_TIMEOUT
    ) as client:

        companies_data = fetch_data(
            client,
            f"{feed_url}/v1/companies"
        )

        save_companies(
            companies_data["companies"]
        )

        cursor = None

        visited_cursors = set()

        while True:

            params = {}

            if cursor is not None:
                params["cursor"] = cursor

            news_data = fetch_data(
                client,
                f"{feed_url}/v1/news",
                params=params
            )

            for article in news_data["articles"]:

                if not validate_article(article):

                    if isinstance(article, dict):
                        article_id = article.get("id")

                        if isinstance(article_id, str):
                            if article_id.strip():
                                rejected.add(article_id)

                    continue

                if save_article(article):
                    stored += 1

            cursor = news_data["next_cursor"]

            if cursor is None:
                break

            if cursor in visited_cursors:
                raise RuntimeError(
                    "Repeated pagination cursor"
                )

            visited_cursors.add(cursor)

    # Rebuild article-company relationships
    rebuild_article_mappings()

    return {
        "stored": stored,
        "rejected": sorted(rejected)
    }   