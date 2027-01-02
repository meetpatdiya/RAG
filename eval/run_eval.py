import json
import os
import sys
from datetime import datetime

# Ensure project root is on sys.path when running `python eval/run_eval.py` directly
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.retriever import retrieve

EVAL_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_PATH = os.path.join(EVAL_DIR, "questions.json")
RESULTS_PATH = os.path.join(EVAL_DIR, "results.json")


def run_eval(k=4, retrieval_only=False):
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        questions = json.load(f)

    generate_answer = None
    if not retrieval_only:
        from src.generator import generate_answer as _generate_answer
        generate_answer = _generate_answer

    results = []
    answerable_total = 0
    retrieval_hits = 0
    unanswerable_total = 0
    correct_refusals = 0

    for item in questions:
        qid = item["id"]
        qtype = item["type"]
        question = item["question"]
        expected_source = item["source"]
        expected_page = item["page"]

        chunks = retrieve(question, k=k)
        retrieved_pages = [(c["source"], c["page"]) for c in chunks]

        is_answerable = expected_source is not None and expected_page is not None
        hit = None
        if is_answerable:
            answerable_total += 1
            hit = (expected_source, expected_page) in retrieved_pages
            if hit:
                retrieval_hits += 1

        answer = None
        refused_correctly = None
        if generate_answer is not None:
            answer = generate_answer(question, chunks)
            if not is_answerable:
                unanswerable_total += 1
                refused_correctly = "don't know" in (answer or "").lower()
                if refused_correctly:
                    correct_refusals += 1

        status = (
            ("HIT" if hit else "MISS")
            if is_answerable
            else "UNANSWERABLE"
        )
        print(f"[{qid:02d}] {status:12s} | expected={expected_source} p.{expected_page} | got={retrieved_pages}")

        results.append({
            "id": qid,
            "type": qtype,
            "question": question,
            "expected_answer": item["answer"],
            "expected_source": expected_source,
            "expected_page": expected_page,
            "retrieval_hit": hit,
            "refused_correctly": refused_correctly,
            "answer": answer,
            "retrieved_chunks": chunks,
        })

    hit_rate = (retrieval_hits / answerable_total) if answerable_total else 0.0
    refusal_rate = (correct_refusals / unanswerable_total) if unanswerable_total else None

    summary = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "top_k": k,
        "retrieval_only": retrieval_only,
        "total_questions": len(questions),
        "answerable_questions": answerable_total,
        "retrieval_hits": retrieval_hits,
        "retrieval_hit_rate": round(hit_rate, 4),
        "unanswerable_questions": unanswerable_total,
        "correct_refusals": correct_refusals,
        "refusal_rate": round(refusal_rate, 4) if refusal_rate is not None else None,
    }

    output = {
        "summary": summary,
        "results": results,
    }

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print("\n=== SUMMARY ===")
    print(f"Retrieval Hit Rate@{k}: {retrieval_hits}/{answerable_total} ({hit_rate * 100:.1f}%)")
    if refusal_rate is not None:
        print(f"Unanswerable Refusal Rate: {correct_refusals}/{unanswerable_total} ({refusal_rate * 100:.1f}%)")
    print(f"Saved full results to: {RESULTS_PATH}")


if __name__ == "__main__":
    retrieval_only_flag = "--retrieval-only" in sys.argv
    run_eval(k=4, retrieval_only=retrieval_only_flag)
