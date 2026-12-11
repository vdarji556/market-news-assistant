import sqlite3
from contextlib import contextmanager

from app.config import DATABASE_PATH


@contextmanager
def get_db():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        str(DATABASE_PATH),
        timeout=10
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def init_db():

    with get_db() as db:

        db.executescript("""
            CREATE TABLE IF NOT EXISTS companies (
                ticker TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                aliases TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS articles (
                id TEXT PRIMARY KEY,
                version INTEGER NOT NULL,
                status TEXT NOT NULL,
                headline TEXT NOT NULL,
                body TEXT NOT NULL,
                source TEXT,
                published_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS article_companies (
                article_id TEXT NOT NULL,
                ticker TEXT NOT NULL,

                PRIMARY KEY (article_id, ticker),

                FOREIGN KEY (article_id)
                    REFERENCES articles(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (ticker)
                    REFERENCES companies(ticker)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id TEXT PRIMARY KEY,
                tickers TEXT DEFAULT '[]',
                pending_delete TEXT
            );

            CREATE TABLE IF NOT EXISTS deleted_companies (
                ticker TEXT PRIMARY KEY
            );

            CREATE INDEX IF NOT EXISTS idx_articles_date
            ON articles(published_at);

            CREATE INDEX IF NOT EXISTS idx_company_ticker
            ON article_companies(ticker);
        """)