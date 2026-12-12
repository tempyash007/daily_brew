## Session log — 2026-12-12

### Request

Update the Part B README with the saved evaluation results, then record a transcript/session log in `ai-logs/ai_logs.md`.

### Files inspected

* `README.md`
* `results/table.md`
* `results/results_baseline.json`
* `results/results_mine.json`

### Observed saved evaluation

Both result JSON files contain 15 records. The saved comparison table reported:

```text
Baseline: avg input 943.8, avg output 152.7, estimated Rs 21.55/1,000, avg latency 0.89 s, good 15/15
Mine:     avg input 187.9, avg output 97.4,  estimated Rs 8.00/1,000,  avg latency 1.76 s, good 15/15
```

### Changes made

* Replaced the placeholder results table in `README.md` with the saved 15-question measurements.
* Added a note that the good-answer counts come from the hand-scored grading file.

No API calls or evaluations were run during this README/log update.

***

## Codex session history

### 2026-12-12 — Project instructions

User requested a root `AGENT.md` for the Daily Brew take-home project.

Completed:

* Added `AGENT.md` with Python-only guidance, minimal dependencies, plain `sqlite3`, baseline protection, `.env` requirements, API budget limits, readability expectations, and a placeholder run section.
* Existing empty `AGENTS.md` was left untouched.

### 2026-12-12 — Part B LLM wrapper and knowledge base

User requested:

* OpenAI-compatible `llm.py` using values from `.env`.
* API usage-based token counts and configurable INR cost calculation.
* JSON disk cache controlled by an environment variable.
* 18 KB entries in `kb/`.
* Baseline wired only to `call_llm`.
* `.env.example` variables.

Completed:

* Implemented `llm.py` with `call_llm`, `cost_inr`, JSON caching, and model selection.
* Added `kb-001.md` through `kb-018.md`.
* Added the required environment variable names to `.env.example`.
* Wired `baseline.py` to import `call_llm` from `llm.py`.
* Did not run the full evaluation.

### 2026-12-12 — Evaluation set

User requested a 15-question WhatsApp-style evaluation set.

Completed:

* Added 15 questions to `eval/questions.txt`.
* Added matching expectations to `eval/expected.md`.
* Added the empty scoring header to `eval/grading.csv`.
* Covered medical, off-topic, angry order, Hinglish, unknown, order-status, brewing, storage, caffeine, products, and offers cases.

### 2026-12-12 — Brew Buddy retrieval improvement

User requested a cheaper `brewbuddy.py` implementation.

Completed:

* Added BM25 retrieval with `rank-bm25`.
* Indexed each KB topic/keyword and text.
* Limited normal LLM context to three entries.
* Added forced `kb-003` health-safety inclusion for medical questions.
* Added English and Hinglish order-status shortcut with zero LLM tokens.
* Added low-confidence fallback with `LOW_CONFIDENCE_THRESHOLD`.
* Added limited Hinglish query expansion so `cold brew kitne din chalega?` retrieves storage guidance.
* Added retrieval-only reporting in the main block.

Verification:

* Ran the 15-question retrieval check without LLM calls.
* Confirmed order shortcuts for English and Hinglish order questions.
* Confirmed medical questions included `kb-003` in effective context.
* Confirmed off-topic and unknown questions triggered low-confidence fallback.

### 2026-12-12 — Evaluation runner

User requested baseline-versus-mine measurement.

Completed:

* Implemented `run_eval.py` with `--limit N`.
* Added result JSON output for both versions.
* Added running input/output token totals.
* Added cost formula, prices, exchange rate, cache status, and model output.
* Added `results/table.md` generation with pending grading support.
* Drafted the Part B section of `README.md`.

Verification:

* Syntax parsing passed.
* A limited `--limit 2` run completed with four model calls total.
* The run used the same configured small model for both versions.
* The run saved both result JSON files and `results/table.md`.
* No full evaluation was run by this session.

### 2026-12-12 — README and log update

User requested the README be updated and this log be maintained.

Observed saved 15-question results:

```text
Baseline: avg input 943.8, avg output 152.7, estimated Rs 21.55/1,000, avg latency 0.89 s, good 15/15
Mine:     avg input 187.9, avg output 97.4,  estimated Rs 8.00/1,000,  avg latency 1.76 s, good 15/15
```

Updated:

* Replaced the README placeholder table with the saved measurements.
* Added this chronological session history.

---

## Part C session history — 2026-12-12

### Support tool structure and data

User requested a new `support_tool/` folder for the internal order-support tool.

Completed:

* Created `data/`, `templates/`, and `tests/` folders.
* Added reproducible `make_orders.py` with fixed seed `20261212`.
* Preserved the four supplied sample orders and two tickets.
* Generated 1,000 orders and 40 tickets.
* Included all four order statuses, packed orders without courier/AWB, repeated customers, repeated open tickets, and old shipped orders.
* Added `db.py` to rebuild `support.db` with primary keys and the requested indexes.

Verified data:

```text
orders: 1000
tickets: 40
order statuses: delivered 401, packed 163, returned 96, shipped 340
ticket statuses: closed 13, open 27
old shipped orders for 2026-11-26: 280
```

### Query layer

User requested plain, parameterized SQLite queries.

Completed in `queries.py`:

* Search by phone, order ID, and AWB.
* Return all matching customer orders newest first.
* Return the latest order for a phone number.
* Join open tickets with each customer’s latest order.
* Flag shipped orders older than seven days using a parameterized reference date.
* Flag customers with more than one open ticket.
* Added a demo block using reference date `2026-11-26`.

Verification:

```text
phone search: 68 orders, newest DB10438
order search DB10232: returned all orders for that customer
AWB search DL883201: 68 customer orders
latest order: DB10438
open tickets joined: 27
old shipped flag: 280
repeat open-ticket customers: 7
empty search: []
```

### Suggested replies and web page

Completed:

* Added short status-specific reply templates for packed, shipped, delivered, and returned orders.
* Added a no-order fallback reply.
* Added FastAPI routes for the page, search, tickets, and flags.
* Added a single Jinja2/vanilla-JS page with search, flag counts, highlighted delayed orders, editable replies, and Copy buttons.
* No real message sending was added.

Route smoke test:

```text
GET /: 200
GET /api/search: 200, 72 orders returned
GET /api/tickets: 200, 27 open tickets with suggested replies
GET /api/flags: 200, 340 delayed shipments, 7 repeat-ticket customers
```

The initial server start was attempted from the project root and failed with `Could not import module "app"`. The documented fix is to start Uvicorn from `support_tool/`, or use `--app-dir support_tool` from the project root.

### Search benchmark and tests

Completed:

* Added `bench_search.py` using a temporary 100,000-row SQLite database.
* Added six focused tests in `tests/test_queries.py`.

The first test command could not start because `pytest` was not installed. After installing the declared dependency, one assertion failed because the test expected the two delayed rows in the opposite order. The query was correct and the test expectation was fixed.

Final test result:

```text
6 passed, 1 warning
```

Final benchmark:

```text
| Lookup   | Without index (ms) | With index (ms) |
| phone    | 10.5881             | 0.0639          |
| order ID | 0.0704              | 0.0640          |
| AWB      | 10.9356             | 0.0679          |
```

The phone query plan changed from `SCAN orders` to `SEARCH orders USING INDEX idx_bench_phone_created`. The temporary benchmark database was deleted and `support.db` was not modified.
