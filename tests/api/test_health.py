
def test_health_check(base_url, api_client):

    response = api_client.get(f"{base_url}/health")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["status"] == "healthy"
    assert response_data["application"] == "RAGShield AI"
