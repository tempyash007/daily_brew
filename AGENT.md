# Daily Brew project instructions

- Use Python only. Do not add code in other languages.
- Keep dependencies minimal and limited to:
  `openai`, `python-dotenv`, `rank-bm25`, `fastapi`, `uvicorn`, `jinja2`, `pytest`, and `httpx`.
- Use Python's built-in `sqlite3` with plain SQL. Do not use an ORM.
- Never change the logic of `baseline.py`; only plug in or replace `call_llm`.
- Read API keys only from `.env`. Never hard-code or commit secrets.
- Keep total API spend well below Rs 200.
- Cache model responses during development, and do not run the full evaluation casually.
- Prefer simple, readable code that can be explained line by line in a live interview.
- Add short comments when the reason for a choice is not obvious.
- Do not add features that were not requested.

## Running the project

The run commands will be added later. Keep this section updated when commands are finalized.
