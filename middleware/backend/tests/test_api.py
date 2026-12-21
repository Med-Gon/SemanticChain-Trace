import pytest

def test_root_endpoint(test_client):
    response = test_client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]

def test_harvest_event_ingestion(test_client):
    payload = {
        "batch_id": "STW-LOT-999",
        "farm_name": "Test Farm Larache",
        "region": "Larache",
        "variety": "Camarosa",
        "brix": 8.2,
        "notes": "Premium grade test lot",
        "image": None
    }
    
    response = test_client.post("/api/v1/trace/harvest", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "trust_metrics" in data
    assert "verifiable_credential" in data
    assert data["verification"]["verified"] is True
    assert data["shacl"]["conforms"] is True
    assert data["event_anchor"] is not None
    assert data["credential_anchor"] is not None
    assert data["verifiable_credential"]["proof"]["cryptosuite"] == "eddsa-jcs-2022"
    assert "rdf_output" in data

def test_iot_telemetry_threshold_alert(test_client):
    # Standard reading (safe temperature)
    payload_safe = {
        "batch_id": "STW-LOT-999",
        "temperature": 4.5,
        "humidity": 65.0,
        "device_id": "IoT-TEMP-01"
    }
    response_safe = test_client.post("/api/v1/iot/telemetry", json=payload_safe)
    assert response_safe.status_code == 200
    assert response_safe.json()["status"] == "success"

    # High temperature breaching cold chain threshold (>8.0°C)
    payload_danger = {
        "batch_id": "STW-LOT-999",
        "temperature": 12.4,
        "humidity": 70.0,
        "device_id": "IoT-TEMP-01"
    }
    response_danger = test_client.post("/api/v1/iot/telemetry", json=payload_danger)
    assert response_danger.status_code == 200
    assert response_danger.json()["status"] == "warning"
    assert response_danger.json()["data"]["type"] == "Cold Chain Breached"

def test_get_alerts_and_history(test_client):
    response_alerts = test_client.get("/api/v1/iot/alerts")
    assert response_alerts.status_code == 200
    assert isinstance(response_alerts.json(), list)

    response_history = test_client.get("/api/v1/iot/history")
    assert response_history.status_code == 200
    assert isinstance(response_history.json(), list)
