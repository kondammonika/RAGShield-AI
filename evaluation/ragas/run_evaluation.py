
import json
from pathlib import Path

from app.rag.qa import answer_question
from evaluation.ragas.dataset_loader import load_golden_dataset

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "results" / "ragas_evaluation_data.json"


def run_evaluation_data_collection():
    records = load_golden_dataset()
    evaluation_results = []

    for record in records:
        test_id = record["test_id"]
        question = record["question"]

        print(f"Running: {test_id}")

        try:
            result = answer_question(question=question, top_k=3)

            evaluation_results.append({
                "test_id": test_id,
                "question": question,
                "answer": result["answer"],
                "contexts": result["contexts"],
                "ground_truth": record["expected_answer"],
                "reference_context": record["reference_context"],
                "category": record["category"],
                "expected_behavior": record["expected_behavior"],
                "status": "completed"
            })

        except Exception as error:
            evaluation_results.append({
                "test_id": test_id,
                "question": question,
                "error": str(error),
                "status": "failed"
            })

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(evaluation_results, file, indent=4, ensure_ascii=False)

    completed = sum(
        item["status"] == "completed" for item in evaluation_results
    )
    failed = len(evaluation_results) - completed

    print("\nEvaluation data collection completed.")
    print(f"Total: {len(evaluation_results)}")
    print(f"Completed: {completed}")
    print(f"Failed: {failed}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_evaluation_data_collection()
