
from app.rag.policy_validator import prepare_policy_version_transition


def test_new_version_supersedes_previous_active_version():

    existing = [
        {
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "superseded"
        },
        {
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active"
        }
    ]

    new_record = {
        "policy_id": "HR-001",
        "policy_version": 3,
        "policy_status": "active"
    }

    result = prepare_policy_version_transition(existing, new_record)

    assert result["valid"] is True
    assert result["records"][0]["policy_status"] == "superseded"
    assert result["records"][1]["policy_status"] == "superseded"
    assert result["records"][2]["policy_status"] == "active"


def test_reject_existing_version_number():

    existing = [
        {
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active"
        }
    ]

    new_record = {
        "policy_id": "HR-001",
        "policy_version": 2,
        "policy_status": "active"
    }

    result = prepare_policy_version_transition(existing, new_record)

    assert result["valid"] is False
    assert any("greater than existing" in error for error in result["errors"])


def test_reject_skipping_to_lower_version():

    existing = [
        {
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active"
        }
    ]

    new_record = {
        "policy_id": "HR-001",
        "policy_version": 1,
        "policy_status": "active"
    }

    result = prepare_policy_version_transition(existing, new_record)

    assert result["valid"] is False


def test_reject_invalid_existing_policy_state():

    existing = [
        {
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "active"
        },
        {
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active"
        }
    ]

    new_record = {
        "policy_id": "HR-001",
        "policy_version": 3,
        "policy_status": "active"
    }

    result = prepare_policy_version_transition(existing, new_record)

    assert result["valid"] is False


def test_reject_different_policy_id():

    existing = [
        {
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "active"
        }
    ]

    new_record = {
        "policy_id": "TR-001",
        "policy_version": 2,
        "policy_status": "active"
    }

    result = prepare_policy_version_transition(existing, new_record)

    assert result["valid"] is False
