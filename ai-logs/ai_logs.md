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