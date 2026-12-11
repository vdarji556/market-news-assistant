# Development Notes

## 1. Technical Decisions

### SQLite instead of PostgreSQL

SQLite was selected because it is lightweight, persistent and does not require a separate database server. PostgreSQL would be more suitable for larger production workloads.

### Hybrid Processing instead of LLM-only Processing

Rules handle common cases, while Gemini assists with uncertain classifications. An LLM-only approach was avoided to reduce API dependency, cost and response time.

### Direct Gemini API instead of LangChain

HTTPX is used to communicate directly with Gemini. LangChain was not required because the application does not need a complex agent or retrieval pipeline.

## 2. Model Usage

Gemini is used for:

- Uncertain event extraction.
- Uncertain sentiment classification.
- Uncertain chat intent detection.

Gemini is not used for:

- Database operations.
- Article validation.
- Version management.
- Company matching.
- Deletion confirmation.
- Common rule-based classifications.

The application works without an external API key using deterministic rules.

## 3. AI-Assisted Development

AI tools were used to assist with coding, debugging and evaluation preparation.

During development, an article containing suspicious instructions was incorrectly classified as positive. Suspicious-text filtering and supporting-quote validation were added to reduce this problem.

These measures provide basic protection but do not guarantee complete prompt-injection security.

## 4. Scaling to 100,000 Articles

For a larger dataset, I would make the following changes:

- Replace SQLite with PostgreSQL.
- Use background workers for ingestion and processing.
- Store extracted events and sentiment results.
- Process only new or updated articles.
- Add database indexes and caching.
- Reduce repeated LLM requests.

These improvements would reduce processing time and improve scalability.

## 5. Evaluation Results

The existing evaluation report contains:

| Metric | Result |
|---|---|
| Total tests | 38 |
| Passed | 38 |
| Failed | 0 |
| Pass rate | 100% |
| Average chat response time | 546.28 ms |

The detailed results are available in `evaluation/results.json`.

## 6. Cost and Response Time

Rules mode has no external LLM API cost.

Gemini cost depends on model pricing, input tokens and output tokens. Exact per-message API cost was not measured.

The recorded average chat response time is approximately 0.55 seconds. Response time may increase when an external Gemini request is required.

## 7. Known Limitations

- Rules may miss complex or unusual language patterns.
- Fuzzy matching may produce incorrect matches in ambiguous cases.
- Event deduplication may require improvement for larger datasets.
- Gemini depends on external API availability.
- Prompt-injection filtering requires further improvement for production use.

The implementation prioritizes simplicity, reliability and the required assignment functionality.