
import os
import pytest
import requests


@pytest.fixture(scope="session")
def base_url():
    return os.getenv(
        "RAGSHIELD_BASE_URL",
        "http://127.0.0.1:8000"
    )


@pytest.fixture(scope="session")
def api_client():
    session = requests.Session()

    yield session

    session.close()
