import json
import re
from html import unescape

from rapidfuzz import fuzz

from app.database import get_db


def normalize(text):

    text = unescape(text)

    text = re.sub(r"<[^>]+>", " ", text)

    text = text.casefold()

    text = re.sub(r"[^\w\s]", " ", text)

    return " ".join(text.split())


def get_companies():

    with get_db() as db:

        rows = db.execute(
            "SELECT * FROM companies"
        ).fetchall()

        return [
            {
                "ticker": row["ticker"],
                "name": row["name"],
                "aliases": json.loads(row["aliases"])
            }
            for row in rows
        ]


def contains_phrase(text, phrase):

    pattern = (
        r"\b"
        + re.escape(normalize(phrase))
        + r"\b"
    )

    return bool(re.search(pattern, text))


def match_companies(text, allow_fuzzy=False):

    text = normalize(text)

    companies = get_companies()

    matched = set()

    # Full company name and ticker matching

    for company in companies:

        if (
            contains_phrase(text, company["name"])
            or contains_phrase(text, company["ticker"])
        ):

            matched.add(company["ticker"])

    # Full names take priority over aliases

    if matched:
        return sorted(matched)

    # Alias matching

    for company in companies:

        for alias in company["aliases"]:

            if contains_phrase(text, alias):

                matched.add(company["ticker"])

    if matched:
        return sorted(matched)

    # Typo handling for chat queries

    if allow_fuzzy:

        scores = {}

        for company in companies:

            names = [
                company["name"],
                company["ticker"],
                *company["aliases"]
            ]

            score = max(
                fuzz.partial_ratio(
                    text,
                    normalize(name)
                )
                for name in names
            )

            if score >= 85:

                scores[company["ticker"]] = score

        if scores:

            best_score = max(scores.values())

            return sorted([
                ticker
                for ticker, score in scores.items()
                if score >= best_score - 3
            ])

    return []
def rebuild_article_mappings():

    companies = get_companies()

    with get_db() as db:

        db.execute(
            "DELETE FROM article_companies"
        )

        articles = db.execute(
            """
            SELECT id, headline, body
            FROM articles
            WHERE status = 'published'
            """
        ).fetchall()

        deleted = {
            row["ticker"]
            for row in db.execute(
                "SELECT ticker FROM deleted_companies"
            ).fetchall()
        }

        for article in articles:

            text = normalize(
                article["headline"]
                + " "
                + article["body"]
            )

            for company in companies:

                ticker = company["ticker"]

                if ticker in deleted:
                    continue

                matched = (
                    contains_phrase(
                        text,
                        company["name"]
                    )
                    or contains_phrase(
                        text,
                        ticker
                    )
                )

                if matched:

                    db.execute(
                        """
                        INSERT OR IGNORE
                        INTO article_companies (
                            article_id,
                            ticker
                        )
                        VALUES (?, ?)
                        """,
                        (article["id"], ticker)
                    )