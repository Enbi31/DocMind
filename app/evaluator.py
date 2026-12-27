import csv
import json
import os
from openpyxl import Workbook
from openpyxl.styles import Font
from app.qa_service import QAService

PDF_PATH = os.path.join("data", "curriculum.pdf")
QUESTIONS_PATH = os.path.join("evaluation", "questions.json")
CSV_OUT = os.path.join("evaluation", "evaluation_results.csv")
XLSX_OUT = os.path.join("evaluation", "evaluation_report.xlsx")


def score_response(item: dict, result: dict) -> tuple[int, int]:
    """
    Transparent heuristic rubric (verify manually before final submission):
    - Unanswerable: correct=1 if abstained, else hallucinated=1.
    - Answerable: correct=1 if at least one expected keyword is present AND not abstained.
      hallucinated=1 if not abstained and zero expected keywords appear.
    """
    ans_lower = result["answer"].lower()
    abstained = result["abstained"]

    if item["category"] == "unanswerable":
        if abstained:
            return 1, 0
        return 0, 1

    keywords = [k.lower() for k in item.get("expected_keywords", [])]
    matched = any(k in ans_lower for k in keywords) if keywords else False

    if matched and not abstained:
        return 1, 0
    if abstained:
        return 0, 0
    return 0, 1


def run_experiment(qa: QAService, questions: list[dict], top_k: int, run_label: str) -> tuple[list[dict], dict]:
    rows = []
    total_time = 0.0
    total_mem = 0.0
    correct_count = 0
    hallucination_count = 0

    for idx, item in enumerate(questions, start=1):
        print(f"[{run_label}] Q{idx}/{len(questions)} ({item['category']}): {item['question']}", flush=True)
        try:
            res = qa.ask(item["question"], top_k=top_k)
        except Exception as exc:
            print(f"  [Warning] Q{idx} failed: {exc}", flush=True)
            res = {
                "answer": f"Error: {exc}",
                "source_pages": [],
                "abstained": False,
                "response_time_sec": 0.0,
                "memory_mb": 0.0
            }
        correct, hallucinated = score_response(item, res)

        total_time += res["response_time_sec"]
        total_mem += res["memory_mb"]
        correct_count += correct
        hallucination_count += hallucinated

        rows.append({
            "run": run_label,
            "top_k": top_k,
            "id": item["id"],
            "category": item["category"],
            "question": item["question"],
            "expected_answer": item["expected_answer"],
            "model_answer": res["answer"],
            "source_pages": ", ".join(map(str, res["source_pages"])),
            "abstained": res["abstained"],
            "correct": correct,
            "hallucinated": hallucinated,
            "response_time_sec": res["response_time_sec"],
            "memory_mb": res["memory_mb"]
        })

    n = len(questions)
    summary = {
        "run": run_label,
        "top_k": top_k,
        "accuracy_pct": round((correct_count / n) * 100, 2),
        "avg_response_time_sec": round(total_time / n, 2),
        "avg_memory_mb": round(total_mem / n, 2),
        "hallucination_rate_pct": round((hallucination_count / n) * 100, 2)
    }
    return rows, summary


def main():
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        questions = json.load(f)

    qa = QAService(chunk_size=600, overlap=100)
    qa.load_pdf(PDF_PATH)

    rows_a, sum_a = run_experiment(qa, questions, top_k=3, run_label="Baseline (top_k=3)")
    rows_b, sum_b = run_experiment(qa, questions, top_k=2, run_label="Experiment (top_k=2)")
    all_rows = rows_a + rows_b

    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = "Summary Comparison"
    ws_sum.append(["Run", "top_k", "Accuracy (%)", "Avg Response Time (s)", "Avg Python RAM (MB)", "Hallucination Rate (%)"])
    for cell in ws_sum[1]:
        cell.font = Font(bold=True)
    for s in (sum_a, sum_b):
        ws_sum.append([s["run"], s["top_k"], s["accuracy_pct"], s["avg_response_time_sec"], s["avg_memory_mb"], s["hallucination_rate_pct"]])

    ws_det = wb.create_sheet("All 25 Questions")
    headers = list(all_rows[0].keys())
    ws_det.append(headers)
    for cell in ws_det[1]:
        cell.font = Font(bold=True)
    for r in all_rows:
        ws_det.append([r[h] for h in headers])

    wb.save(XLSX_OUT)
    print("\n=== EVALUATION COMPLETE ===")
    print("Baseline:", sum_a)
    print("Experiment:", sum_b)
    print(f"Saved: {CSV_OUT} and {XLSX_OUT}")


if __name__ == "__main__":
    main()