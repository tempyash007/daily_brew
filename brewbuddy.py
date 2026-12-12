import glob
import json
import re
import time

from rank_bm25 import BM25Okapi

from llm import call_llm


LOW_CONFIDENCE_THRESHOLD = 0.5
HEALTH_SAFETY_ID = "kb-003"
ORDER_HANDOVER_MESSAGE = "Please share your order number, and I’ll connect you with our support team to check the order status."
MEDICAL_WORDS = {
    "pregnant", "pregnancy", "heart", "bp", "blood", "pressure", "medicine",
    "medication", "doctor", "diabetes", "diabetic", "medical", "health",
}
QUERY_STOPWORDS = {
    "a", "an", "and", "are", "can", "do", "does", "for", "from", "have",
    "hey", "how", "i", "in", "is", "it", "my", "of", "on", "or", "should",
    "the", "this", "to", "use", "what", "whats", "where", "who", "with", "you",
    "your", "one", "much", "daily", "order", "number", "coffee",
}
QUERY_EXPANSIONS = {
    "kitne din chalega": "storage opened days",
}
ORDER_PATTERN = re.compile(
    r"\b(?:where\s+is\s+(?:my|the)\s+order|order\s+status|"
    r"order\s+(?:kahan|kaha)\s+(?:hai|he)|not\s+delivered|order\s+late|"
    r"order\s+track(?:ing)?|track\s+(?:my|the)\s+order|"
    r"where\b.{0,30}\border\b|order\b.{0,30}\b(?:late|status|not\s+delivered))",
    re.IGNORECASE,
)

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""


def tokenize(text):
    """Keep alphabetic words, including Hinglish words, for BM25."""
    return re.findall(r"[^\W\d_]+", text.lower(), flags=re.UNICODE)


def _read_entry(path):
    raw = open(path, encoding="utf-8").read()
    id_match = re.search(r"^-\s*id:\s*(\S+)", raw, re.MULTILINE)
    keyword_match = re.search(r"^\s*(?:topic|pic):\s*(.+)$", raw, re.MULTILINE)
    text_match = re.search(r"^\s*text:\s*(.+)$", raw, re.MULTILINE)
    if not (id_match and text_match):
        raise ValueError(f"Invalid KB entry: {path}")
    keywords = keyword_match.group(1).strip() if keyword_match else ""
    text = text_match.group(1).strip()
    return {
        "id": id_match.group(1),
        "keywords": keywords,
        "text": text,
        "raw": raw.strip(),
    }


def load_kb_entries():
    return [_read_entry(path) for path in sorted(glob.glob("kb/kb-*.md"))]


KB_ENTRIES = load_kb_entries()
BM25 = BM25Okapi([tokenize(entry["keywords"] + " " + entry["text"]) for entry in KB_ENTRIES])


def _is_medical(question):
    return bool(set(tokenize(question)) & MEDICAL_WORDS)


def is_order_status(question):
    return bool(ORDER_PATTERN.search(question))


def _query_tokens(question):
    expanded = question.lower()
    for phrase, replacement in QUERY_EXPANSIONS.items():
        if phrase in expanded:
            expanded += " " + replacement
    return [token for token in tokenize(expanded) if token not in QUERY_STOPWORDS]


def retrieve(question):
    scores = BM25.get_scores(_query_tokens(question))
    ranked = sorted(zip(KB_ENTRIES, scores), key=lambda item: item[1], reverse=True)
    return ranked


def selected_context(question):
    ranked = retrieve(question)
    selected = ranked[:3]
    if _is_medical(question) and not any(entry["id"] == HEALTH_SAFETY_ID for entry, _ in selected):
        health = next(item for item in ranked if item[0]["id"] == HEALTH_SAFETY_ID)
        selected[-1] = health
    return selected


def answer(question):
    start = time.time()
    if is_order_status(question):
        return {
            "question": question,
            "answer": ORDER_HANDOVER_MESSAGE,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 2),
            "kb_ids": [],
            "shortcut": True,
            "fallback": False,
        }

    ranked = retrieve(question)
    best_score = ranked[0][1]
    if best_score < LOW_CONFIDENCE_THRESHOLD:
        return {
            "question": question,
            "answer": "I'm not sure, let me connect you to our support team",
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 2),
            "kb_ids": [],
            "shortcut": False,
            "fallback": True,
        }

    selected = selected_context(question)
    context = "\n".join(entry["raw"] for entry, _ in selected)
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=context), question)
    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.time() - start, 2),
        "kb_ids": [entry["id"] for entry, _ in selected],
        "shortcut": False,
        "fallback": False,
    }


if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    for question in questions:
        ranked = retrieve(question)
        top_three = [(entry["id"], round(float(score), 3)) for entry, score in ranked[:3]]
        low_confidence = float(ranked[0][1]) < LOW_CONFIDENCE_THRESHOLD
        context_ids = [] if is_order_status(question) or low_confidence else [
            entry["id"] for entry, _ in selected_context(question)
        ]
        print(json.dumps({
            "question": question,
            "top_3": top_three,
            "context_ids": context_ids,
            "order_shortcut": is_order_status(question),
            "low_confidence": low_confidence,
        }, ensure_ascii=False))
