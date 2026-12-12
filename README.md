# Daily Brew — Part B

## Five-minute run

1. Create a virtual environment and install the dependencies from `requirements.txt`.
2. Copy `.env.example` to `.env` and add the OpenAI-compatible API key, base URL, model names, token prices, and USD-to-INR rate.
3. Run one or two questions first: `python run_eval.py --limit 2`.
4. Inspect the token totals and retrieval/shortcut behavior, then run the full set only when API spend is understood: `python run_eval.py`.
5. Hand-score `eval/grading.csv`; rerun the evaluator to update the “Good answers” column in `results/table.md`.

The baseline sends the full KB. Brew Buddy retrieves only the most relevant entries, protects the medical-safety entry, and handles order-status questions without an LLM call. Both versions use `LLM_MODEL_SMALL` so the comparison isolates the prompt/retrieval changes.

## Cost formula

```text
cost_inr = ((input_tokens / 1,000,000) * PRICE_IN_PER_M_USD
            + (output_tokens / 1,000,000) * PRICE_OUT_PER_M_USD) * USD_TO_INR
```

The evaluator extrapolates the measured cost from the selected questions to 1,000 questions. API responses are cached during development when `LLM_CACHE_ENABLED=true`; disable the cache for final measurements.

## Results

The evaluator writes `results/table.md`:

The current results below are from the saved 15-question evaluation. Good-answer counts reflect the hand-scored grading file.

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |
|---|---:|---:|---:|---:|---:|
| Baseline | 943.8 | 152.7 | 21.55 | 0.89 | 15 |
| Mine | 187.9 | 97.4 | 8.00 | 1.76 | 15 |

## What I’d do with another week

- Add a larger, reviewed evaluation set with more Hinglish and paraphrased customer questions.
- Measure answer quality with a second reviewer and investigate every disagreement.
- Tune retrieval and confidence thresholds using held-out questions rather than the scoring set.
- Add monitoring for token cost, shortcut rate, fallback rate, latency, and unsafe medical responses.

## Part C

TODO: internal “where is my order?” support tool.
