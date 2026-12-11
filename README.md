# Market News Assistant

A backend application that collects company news, extracts important events, analyzes sentiment and answers user questions through a conversational API.

## Technology Stack

- Python
- FastAPI
- SQLite
- Google Gemini API
- HTTPX
- RapidFuzz
- Uvicorn

## Features

- News ingestion with pagination and retry handling.
- Article validation and version management.
- Company matching with typo handling.
- Event extraction, deduplication and correction handling.
- Company-specific sentiment analysis with supporting quotes.
- Conversational chat with session memory.
- Company comparison.
- Company news deletion with user confirmation.
- Optional Gemini integration with rule-based fallback.

## Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference.

## Configuration

The application supports two modes:

- `rules`: Works without an external LLM API key.
- `gemini`: Uses Gemini to assist with uncertain classifications.

To enable Gemini, configure:

```env
LLM_MODE=gemini
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash-lite
LLM_TIMEOUT=30
```

Gemini is optional. Rule-based processing remains available when Gemini is disabled or an API request fails.

## Running the Application

Start both the news feed and backend:

```bash
python run.py
```

- Backend: http://127.0.0.1:8000
- News Feed: http://127.0.0.1:9000
- Swagger Documentation: http://127.0.0.1:8000/docs

Docker is not required.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /reset | Reset stored data and chat sessions |
| POST | /ingest | Collect and store news articles |
| GET | /companies/{ticker}/timeline | Get company events |
| GET | /companies/{ticker}/sentiment | Get article sentiment |
| POST | /chat | Ask questions about company news |

## Example Requests

### Ingest News

POST /ingest

```json
{
  "feed_url": "http://localhost:9000"
}
```

### Chat

POST /chat

```json
{
  "session_id": "session1",
  "message": "What happened to KOVM?"
}
```

### Follow-up Question

```json
{
  "session_id": "session1",
  "message": "Is its news positive or negative?"
}
```

## Architecture

```text
News Feed
    |
Ingestion Service
    |
SQLite Database
    |
Company Matching
    |
Event and Sentiment Services
    |
Chat Service
    |
FastAPI Response
```

Gemini assists the event, sentiment and chat services when rule-based classification is uncertain.

## Testing

Keep the application running and execute the provided API checks:

```bash
python samples/check.py
```

Run the evaluation script:

```bash
python evaluation/evaluate.py
```

The detailed evaluation results are stored in `evaluation/results.json`.

### Recorded Evaluation Results

| Metric | Result |
|---|---|
| Total tests | 38 |
| Passed | 38 |
| Failed | 0 |
| Pass rate | 100% |
| Average chat response time | 546.28 ms |

These are recorded results from the existing evaluation report. Results may vary between runs and operating modes.

## Security

- API keys are stored in environment variables.
- Private configuration is excluded from version control.
- Suspicious article instructions are filtered.
- AI-generated sentiment quotes are validated against article content.
- Company deletion requires explicit user confirmation.

## Limitations

Rule-based processing may miss complex language patterns. Gemini performance depends on API availability. Additional testing is required for production-scale workloads and stronger prompt-injection protection.