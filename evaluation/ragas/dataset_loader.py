import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

GOLDEN_DATASET_PATH = (
	PROJECT_ROOT / "datasets" / "questions" / "golden_dataset.json"
)


def load_golden_dataset():
	"""Load and validate the golden question dataset."""

	with GOLDEN_DATASET_PATH.open("r", encoding="utf-8") as file:
		dataset = json.load(file)

	if not isinstance(dataset, list):
		raise ValueError("Golden dataset must contain a list.")

	required_fields = {
		"test_id",
		"question",
		"expected_answer",
		"reference_context",
		"expected_behavior",
		"category",
		"priority",
	}

	for record in dataset:
		missing_fields = required_fields - record.keys()

		if missing_fields:
			raise ValueError(
				f"Missing fields in {record.get('test_id')}: "
				f"{missing_fields}"
			)

	return dataset


if __name__ == "__main__":
	records = load_golden_dataset()

	print(f"Total test records loaded: {len(records)}")

	for record in records:
		print(
			f"{record['test_id']} | "
			f"{record['category']} | "
			f"{record['question']}"
		)
