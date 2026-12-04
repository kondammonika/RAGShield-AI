from app.rag.policy_metadata import extract_policy_metadata


def test_extract_active_policy_metadata():
	text = """
	Policy ID: HR-001
	Version: 2
	Status: Active
	"""

	result = extract_policy_metadata(text)

	assert result == {
		"policy_id": "HR-001",
		"policy_version": 2,
		"policy_status": "active",
	}


def test_extract_superseded_policy_metadata():
	text = """
	Policy ID: TR-001
	Version: 1
	Status: Superseded
	"""

	result = extract_policy_metadata(text)

	assert result == {
		"policy_id": "TR-001",
		"policy_version": 1,
		"policy_status": "superseded",
	}


def test_missing_policy_metadata():
	text = "Employees receive 20 days of annual leave."

	result = extract_policy_metadata(text)

	assert result is None


def test_policy_version_is_integer():
	text = """
	Policy ID: HR-001
	Version: 2
	Status: Active
	"""

	result = extract_policy_metadata(text)

	assert isinstance(result["policy_version"], int)
