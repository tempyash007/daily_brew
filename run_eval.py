import argparse
import csv
import json
import os
from pathlib import Path

from baseline import answer as baseline_answer
from brewbuddy import answer as mine_answer
from llm import cost_inr


ROOT = Path(__file__).parent
QUESTION_PATH = ROOT / "eval" / "questions.txt"
RESULTS_DIR = ROOT / "results"
TOTAL_QUESTIONS = 15


def load_questions(limit=None):
    questions = [line.strip() for line in QUESTION_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    return questions[:limit] if limit is not None else questions


def score_status(version):
    grading_path = ROOT / "eval" / "grading.csv"
    with grading_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    scored = [row for row in rows if row.get("version", "").strip().lower() == version and row.get("good", "").strip()]
    if not scored:
        return "pending"
    good_values = {"1", "true", "yes", "y"}
    return str(sum(row["good"].strip().lower() in good_values for row in scored))


def run_version(name, questions, answer_function, running):
    results = []
    for index, question in enumerate(questions, start=1):
        result = answer_function(question)
        results.append(result)
        running["input"] += result["input_tokens"]
        running["output"] += result["output_tokens"]
        print(
            f"[{name}] {index}/{len(questions)} | "
            f"running tokens: input={running['input']}, output={running['output']}, "
            f"total={running['input'] + running['output']}"
        )
    return results


def average(results, field):
    return sum(result[field] for result in results) / len(results)


def estimate_per_1000(results):
    total = sum(cost_inr(result["input_tokens"], result["output_tokens"]) for result in results)
    return total / len(results) * 1000


def write_table(baseline_results, mine_results):
    rows = [
        ("Baseline", baseline_results, score_status("baseline")),
        ("Mine", mine_results, score_status("mine")),
    ]
    lines = [
        "| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (Rs) | Avg latency (s) | Good answers (out of 15) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, results, good in rows:
        lines.append(
            f"| {name} | {average(results, 'input_tokens'):.1f} | "
            f"{average(results, 'output_tokens'):.1f} | {estimate_per_1000(results):.2f} | "
            f"{average(results, 'latency_s'):.2f} | {good} |"
        )
    (RESULTS_DIR / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Compare the Daily Brew baseline and retrieved assistant.")
    parser.add_argument("--limit", type=int, default=None, help="Run only the first N evaluation questions.")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")

    questions = load_questions(args.limit)
    if not questions:
        raise RuntimeError("No evaluation questions found")
    RESULTS_DIR.mkdir(exist_ok=True)

    price_in = os.getenv("PRICE_IN_PER_M_USD")
    price_out = os.getenv("PRICE_OUT_PER_M_USD")
    usd_to_inr = os.getenv("USD_TO_INR")
    if not all((price_in, price_out, usd_to_inr)):
        raise RuntimeError("PRICE_IN_PER_M_USD, PRICE_OUT_PER_M_USD, and USD_TO_INR must be set in .env")

    print("Model used for both versions:", os.getenv("LLM_MODEL_SMALL", "(LLM_MODEL_SMALL missing)"))
    print("Cache enabled:", os.getenv("LLM_CACHE_ENABLED", "true"))
    print("Cost formula: ((input_tokens / 1,000,000) * PRICE_IN_PER_M_USD + (output_tokens / 1,000,000) * PRICE_OUT_PER_M_USD) * USD_TO_INR")
    print("PRICE_IN_PER_M_USD:", price_in)
    print("PRICE_OUT_PER_M_USD:", price_out)
    print("USD_TO_INR:", usd_to_inr)
    print("Questions this run:", len(questions), "of", TOTAL_QUESTIONS)

    running = {"input": 0, "output": 0}
    baseline_results = run_version("baseline", questions, baseline_answer, running)
    mine_results = run_version("mine", questions, mine_answer, running)
    (RESULTS_DIR / "results_baseline.json").write_text(json.dumps(baseline_results, indent=2, ensure_ascii=False), encoding="utf-8")
    (RESULTS_DIR / "results_mine.json").write_text(json.dumps(mine_results, indent=2, ensure_ascii=False), encoding="utf-8")
    write_table(baseline_results, mine_results)
    print("Saved results/results_baseline.json, results/results_mine.json, and results/table.md")


if __name__ == "__main__":
    main()
