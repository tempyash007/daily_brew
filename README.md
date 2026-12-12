# Daily Brew — AI Customer Assistant and Support Tool

Take-home assignment for a fictional D2C coffee brand. The project has two parts:

- **Part B:** reduce AI assistant cost with retrieval, caching, shortcuts, and measurable evaluation.
- **Part C:** give a support team a small internal “where is my order?” tool backed by SQLite.

The code is intentionally small and uses plain Python so the design can be explained line by line in an interview.

## Setup

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

For Part B, copy `.env.example` to `.env` and fill in the API key, compatible endpoint, model names, token prices, and exchange rate. API keys belong only in `.env`; do not commit that file.

## Part B — cheaper Brew Buddy

### What changed

`baseline.py` sends the complete knowledge base with every question. `brewbuddy.py`:

- Uses BM25 retrieval with `rank-bm25` and sends only the top three KB entries.
- Always keeps the health-safety entry for medical questions.
- Handles English and Hinglish order-status questions with a zero-token support handover.
- Falls back without an LLM call when BM25 confidence is low.
- Returns the same core result fields as the baseline plus retrieval and shortcut metadata.

`llm.py` supports OpenAI-compatible providers, usage-based token counts, configurable INR cost calculation, and an on-disk JSON cache. The cache is enabled by default through `LLM_CACHE_ENABLED=true`; disable it for final measurements.

### Run Part B

First check retrieval without spending API budget:

```powershell
python brewbuddy.py
```

Run a small comparison first:

```powershell
python run_eval.py --limit 2
```

Run all 15 questions only after checking the expected API spend:

```powershell
python run_eval.py
```

The evaluator writes:

- `results/results_baseline.json`
- `results/results_mine.json`
- `results/table.md`

Hand-score `eval/grading.csv` and rerun the evaluator to update the good-answer count.

### Cost formula

```text
cost_inr = ((input_tokens / 1,000,000) * PRICE_IN_PER_M_USD
            + (output_tokens / 1,000,000) * PRICE_OUT_PER_M_USD) * USD_TO_INR
```

The reported cost per 1,000 questions extrapolates from the questions run. The evaluator prints the formula, configured prices, exchange rate, cache state, and running token total.

### Part B results

Saved 15-question evaluation results:

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |
|---|---:|---:|---:|---:|---:|
| Baseline | 943.8 | 152.7 | 21.55 | 0.89 | 15 |
| Mine | 187.9 | 97.4 | 8.00 | 1.76 | 15 |

The retrieved version reduced estimated cost by about 63% while matching the saved good-answer score. It has higher average latency because of local retrieval and fallback/shortcut decision work.

## Part C — support tool

### What it includes

- Reproducible synthetic data generation: 1,000 orders and 40 tickets.
- Plain `sqlite3` database rebuild with primary keys and required indexes.
- Search by phone number, order ID, or AWB, returning all customer orders newest first.
- Latest-order lookup and open-ticket joins.
- Delayed shipped-order and multiple-open-ticket flags.
- Short status-based WhatsApp reply suggestions.
- FastAPI page with order search, highlighted delayed orders, ticket replies, editable textareas, and Copy buttons.
- Temporary-database benchmark and focused pytest coverage.

### Build the data and database

From `support_tool/`:

```powershell
cd support_tool
python make_orders.py
python db.py
```

The generator uses a fixed random seed, so rerunning it produces reproducible data. `db.py` safely drops and rebuilds the tables.

### Run the support page

From `support_tool/`:

```powershell
python -m uvicorn app:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The API routes are:

| Route | Purpose |
|---|---|
| `GET /` | Render the support page |
| `GET /api/search?q=...` | Search by phone, order ID, or AWB |
| `GET /api/tickets` | Return open tickets with latest orders and suggested replies |
| `GET /api/flags` | Return delayed shipments and repeat open-ticket customers |

### UI verification checklist

1. Confirm the two flag counts appear at the top.
2. Search `9876500011` and verify the newest orders appear first.
3. Search `DB10232` and `DL883201` to check order-ID and AWB lookup.
4. Confirm delayed rows are highlighted.
5. Edit a ticket reply and click **Copy**; no message is sent.

### Tests and benchmark

Run the focused query tests:

```powershell
python -m pytest tests -q
```

Run the isolated 100,000-row benchmark:

```powershell
python bench_search.py
```

The benchmark creates a temporary SQLite database and compares 300 random phone, order-ID, and AWB lookups with and without secondary indexes. It does not modify `support.db`.

Latest benchmark run:

| Lookup | Without index (ms) | With index (ms) |
|---|---:|---:|
| phone | 10.5881 | 0.0639 |
| order ID | 0.0704 | 0.0640 |
| AWB | 10.9356 | 0.0679 |

The phone query plan changed from `SCAN orders` to `SEARCH orders USING INDEX idx_bench_phone_created`, demonstrating why the secondary indexes matter.

## Project layout

```text
daily_brew/
├── baseline.py, brewbuddy.py, llm.py, run_eval.py
├── kb/                         Part B knowledge base
├── eval/                       Questions, expectations, and grading CSV
├── results/                    Evaluation JSON and comparison table
├── support_tool/
│   ├── data/                   Generated orders and tickets CSVs
│   ├── templates/index.html    Single-page support UI
│   ├── tests/test_queries.py   Query tests with hand-made rows
│   ├── make_orders.py
│   ├── db.py, queries.py, replies.py
│   ├── app.py
│   └── bench_search.py
└── requirements.txt
```

## Limitations and next steps

- The support page is an internal prototype with no authentication.
- The Copy button prepares text only; it does not send messages or update tickets.
- A future iteration could add real carrier integrations, ticket updates, audit logging, and a larger reviewed evaluation set.

## If we had 1 lakh orders

Yes, this search should still be fast at 1 lakh orders. I would keep the data in SQLite and retain a primary-key index on `order_id`, an index on `awb`, and the composite index on `(customer_phone, created_at DESC)`. The first two make order-ID and AWB lookups direct, while the composite index finds one customer’s orders and already supports newest-first sorting. These are B-tree indexes, so the database does not need to scan all 100,000 rows. I would confirm the plan with `EXPLAIN QUERY PLAN` and add pagination if a customer has a very large order history. If the support team later needed many concurrent writers or multiple application servers, I would move the same schema to PostgreSQL.
