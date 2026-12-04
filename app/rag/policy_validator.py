
def validate_policy_metadata(records: list[dict]) -> dict:
    errors = []

    if not isinstance(records, list) or not records:
        return {
            "valid": False,
            "errors": ["No policy records provided."]
        }

    grouped = {}

    for record in records:
        if not isinstance(record, dict):
            errors.append("Each policy record must be a dictionary.")
            continue

        policy_id = record.get("policy_id")
        version = record.get("policy_version")
        status = record.get("policy_status")

        if not isinstance(policy_id, str) or not policy_id.strip():
            errors.append("Invalid policy_id: must be a non-empty string.")
            continue

        if (
            isinstance(version, bool)
            or not isinstance(version, int)
            or version <= 0
        ):
            errors.append(
                f"{policy_id}: policy version must be a positive integer."
            )
            continue

        if status not in {"active", "superseded"}:
            errors.append(
                f"{policy_id}: Unsupported status '{status}'."
            )
            continue

        grouped.setdefault(policy_id, []).append(record)

    for policy_id, policy_records in grouped.items():

        versions = [
            record["policy_version"]
            for record in policy_records
        ]

        # Duplicate version check.
        if len(versions) != len(set(versions)):
            errors.append(
                f"{policy_id}: Duplicate version found."
            )

        # Exactly one active version is required.
        active_records = [
            record for record in policy_records
            if record["policy_status"] == "active"
        ]

        if len(active_records) != 1:
            errors.append(
                f"{policy_id}: exactly one active version is required."
            )

        highest_version = max(versions)

        # Older versions must be superseded.
        for record in policy_records:
            version = record["policy_version"]
            status = record["policy_status"]

            if version < highest_version and status != "superseded":
                errors.append(
                    f"{policy_id}: Older version {version} must be superseded."
                )

        # Highest version must be active.
        for record in policy_records:
            if record["policy_version"] == highest_version:
                if record["policy_status"] != "active":
                    errors.append(
                        f"{policy_id}: Highest version {highest_version} must be active."
                    )

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


def prepare_policy_version_transition(
    existing_records: list[dict],
    new_record: dict
) -> dict:

    if not isinstance(existing_records, list):
        return {
            "valid": False,
            "errors": ["Existing records must be a list."]
        }

    if not isinstance(new_record, dict):
        return {
            "valid": False,
            "errors": ["New policy record must be a dictionary."]
        }

    policy_id = new_record.get("policy_id")
    version = new_record.get("policy_version")
    status = new_record.get("policy_status")

    if not isinstance(policy_id, str) or not policy_id.strip():
        return {
            "valid": False,
            "errors": ["Invalid policy_id."]
        }

    if (
        isinstance(version, bool)
        or not isinstance(version, int)
        or version <= 0
    ):
        return {
            "valid": False,
            "errors": ["Policy version must be a positive integer."]
        }

    if status != "active":
        return {
            "valid": False,
            "errors": ["New policy version must be active."]
        }

    # Validate the existing records without requiring a current
    # active version. Historical records may all be superseded.
    existing_versions = []
    existing_active_records = []

    for record in existing_records:

        if not isinstance(record, dict):
            return {
                "valid": False,
                "errors": [
                    "Each existing policy record must be a dictionary."
                ]
            }

        if record.get("policy_id") != policy_id:
            return {
                "valid": False,
                "errors": [
                    "Existing records contain a different policy ID."
                ]
            }

        existing_version = record.get("policy_version")
        existing_status = record.get("policy_status")

        if (
            isinstance(existing_version, bool)
            or not isinstance(existing_version, int)
            or existing_version <= 0
        ):
            return {
                "valid": False,
                "errors": [
                    "Existing policy version must be a positive integer."
                ]
            }

        if existing_status not in {"active", "superseded"}:
            return {
                "valid": False,
                "errors": [
                    f"Unsupported existing policy status '{existing_status}'."
                ]
            }

        existing_versions.append(existing_version)

        if existing_status == "active":
            existing_active_records.append(record)

    # Reject duplicate existing versions.
    if len(existing_versions) != len(set(existing_versions)):
        return {
            "valid": False,
            "errors": [
                f"{policy_id}: Duplicate version found."
            ]
        }

    # Existing policy state cannot have multiple active versions.
    if len(existing_active_records) > 1:
        return {
            "valid": False,
            "errors": [
                f"{policy_id}: exactly one active version is required."
            ]
        }

    # If an active version exists, it must be the highest version.
    if existing_active_records and existing_versions:

        highest_existing_version = max(existing_versions)

        active_version = existing_active_records[0]["policy_version"]

        if active_version != highest_existing_version:
            return {
                "valid": False,
                "errors": [
                    f"{policy_id}: Highest version {highest_existing_version} must be active."
                ]
            }

    # Check duplicate version before checking version ordering.
    if version in existing_versions:
     return {
        "valid": False,
        "errors": [
            f"{policy_id}: Duplicate version found. New policy version must be greater than existing versions."
        ]
    }

    # New version must be greater than existing versions.
    if existing_versions and version <= max(existing_versions):
        return {
            "valid": False,
            "errors": [
                "New policy version must be greater than existing versions."
            ]
        }

    # Prepare the proposed transition without modifying originals.
    transitioned_records = []

    for record in existing_records:
        updated_record = dict(record)
        updated_record["policy_status"] = "superseded"
        transitioned_records.append(updated_record)

    transitioned_records.append(dict(new_record))

    # Validate the final state: old versions superseded,
    # new highest version active.
    final_validation = validate_policy_metadata(
        transitioned_records
    )

    return {
        "valid": final_validation["valid"],
        "errors": final_validation["errors"],
        "records": transitioned_records
    }
