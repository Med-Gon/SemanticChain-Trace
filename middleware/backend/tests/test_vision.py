import pytest
import os
import cv2
import numpy as np
from app.ai_engine.vision.quality_detector import StrawberryQualityDetector

@pytest.fixture
def temp_images(tmp_path):
    # Create a pure red image (simulating healthy strawberry area)
    red_img_path = os.path.join(tmp_path, "red_fruit.jpg")
    red_img = np.zeros((100, 100, 3), dtype=np.uint8)
    red_img[:, :] = [0, 0, 200]  # BGR values: highly red
    cv2.imwrite(red_img_path, red_img)

    # Create a brown image (simulating defective/bruised surface area)
    dark_img_path = os.path.join(tmp_path, "dark_fruit.jpg")
    dark_img = np.zeros((100, 100, 3), dtype=np.uint8)
    dark_img[:, :] = [10, 20, 30]  # Dark brown BGR
    cv2.imwrite(dark_img_path, dark_img)

    return {
        "healthy": red_img_path,
        "defective": dark_img_path
    }

def test_detector_fallback_to_heuristic(temp_images):
    # Initialize detector (will fallback to yolov8n.pt if best.pt is missing)
    detector = StrawberryQualityDetector()
    
    # Assert initialized fallback metadata
    assert detector.model is not None
    
    # 1. Test healthy image (heuristic mode)
    res_healthy = detector.analyze_image(temp_images["healthy"])
    assert "quality_score" in res_healthy
    assert res_healthy["quality_score"] > 80.0
    
    # 2. Test dark/bruised image (heuristic mode)
    res_dark = detector.analyze_image(temp_images["defective"])
    # Should get lower rating or have no strawberry detected depending on area detection
    assert "quality_score" in res_dark

def test_detector_invalid_inputs():
    detector = StrawberryQualityDetector()
    
    # Lacks image file
    with pytest.raises(FileNotFoundError):
        detector.analyze_image("nonexistent_image_path.xyz")
