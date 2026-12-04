import re


def extract_policy_metadata(text: str) -> dict | None:
	"""
	Extract policy ID, version and status from policy document text.

	Returns None when the document does not contain
	all three required policy fields.
	"""

	policy_id_match = re.search(
		r"Policy ID:\s*(.+)",
		text,
		re.IGNORECASE
	)

	version_match = re.search(
		r"Version:\s*(\d+)",
		text,
		re.IGNORECASE
	)

	status_match = re.search(
		r"Status:\s*(Active|Superseded)",
		text,
		re.IGNORECASE
	)

	if not all([
		policy_id_match,
		version_match,
		status_match
	]):
		return None

	return {
		"policy_id": policy_id_match.group(1).strip(),
		"policy_version": int(version_match.group(1)),
		"policy_status": status_match.group(1).lower()
	}
