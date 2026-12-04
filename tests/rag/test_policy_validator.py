import pytest

from app.rag.policy_validator import validate_policy_metadata


def test_valid_policy_versions():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "superseded",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is True
	assert result["errors"] == []


def test_duplicate_policy_version():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("Duplicate version" in error for error in result["errors"])


def test_multiple_active_versions():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "active",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("exactly one active" in error for error in result["errors"])


def test_no_active_version():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "superseded",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "superseded",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("exactly one active" in error for error in result["errors"])


def test_old_version_must_be_superseded():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "active",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("Older version 1" in error for error in result["errors"])


def test_highest_version_must_be_active():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "active",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "superseded",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("Highest version" in error for error in result["errors"])


def test_invalid_policy_id():
	records = [
		{
			"policy_id": "",
			"policy_version": 1,
			"policy_status": "active",
		}
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("policy_id" in error for error in result["errors"])


def test_invalid_version():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": "2",
			"policy_status": "active",
		}
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("positive integer" in error for error in result["errors"])


def test_invalid_policy_status():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "pending",
		}
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is False
	assert any("Unsupported status" in error for error in result["errors"])


def test_multiple_policies_are_validated_independently():
	records = [
		{
			"policy_id": "HR-001",
			"policy_version": 1,
			"policy_status": "superseded",
		},
		{
			"policy_id": "HR-001",
			"policy_version": 2,
			"policy_status": "active",
		},
		{
			"policy_id": "TR-001",
			"policy_version": 1,
			"policy_status": "active",
		},
	]

	result = validate_policy_metadata(records)

	assert result["valid"] is True
	assert result["errors"] == []


def test_empty_records():
	result = validate_policy_metadata([])

	assert result["valid"] is False
	assert any("No policy records" in error for error in result["errors"])
