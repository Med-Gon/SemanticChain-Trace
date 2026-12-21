import pytest
import os
import sys

# Ensure backend directory is in the python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Set environment variables for testing mock compatibility
os.environ["ALLOW_BLOCKCHAIN_MOCK"] = "True"
os.environ["ALLOW_KAFKA_MOCK"] = "True"
os.environ["YOLO_MODEL_PATH"] = "yolov8n.pt"
os.environ["TRUST_WEIGHT_BLOCKCHAIN"] = "0.25"
os.environ["TRUST_WEIGHT_BRIDGE"] = "0.20"
os.environ["TRUST_WEIGHT_AI"] = "0.40"
os.environ["TRUST_WEIGHT_SEMANTIC"] = "0.15"

@pytest.fixture
def test_client():
    from fastapi.testclient import TestClient
    from app.api.main import app
    return TestClient(app)

@pytest.fixture
def empty_graph():
    from rdflib import Graph
    return Graph()
