from pathlib import Path
import requests


BASE_URL = "http://127.0.0.1:8000"
POLICY_DIR = Path("datasets/documents")
POLICY_FILES = [
	"hr_policy_v1.txt",
	"hr_policy_v2.txt",
	"travel_policy_v1.txt",
	"travel_policy_v2.txt",
]


for filename in POLICY_FILES:
	file_path = POLICY_DIR / filename

	print("\n" + "=" * 60)
	print("Uploading:", filename)

	if not file_path.exists():
		print("ERROR: File does not exist:", file_path)
		continue

	try:
		with file_path.open("rb") as file:
			response = requests.post(
				f"{BASE_URL}/api/v1/documents/ingest",
				files={"file": (filename, file, "text/plain")},
				timeout=180,
			)

		print("HTTP Status:", response.status_code)
		print("Response:", response.text)
	except requests.RequestException as error:
		print("Upload failed:", str(error))


print("\nPolicy ingestion process completed.")
