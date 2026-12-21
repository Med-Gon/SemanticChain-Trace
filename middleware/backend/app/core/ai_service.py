import base64
import numpy as np
import cv2
from ultralytics import YOLO
import io
import os
import logging
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIService:
    """
    Image analysis service using YOLOv8 + chrominance heuristic.

    Uses the pre-trained YOLOv8n model (COCO) by default for generic object
    detection, combined with HSV-based chrominance analysis to estimate
    surface defect ratio on strawberry images.

    For disease-specific classification, configure YOLO_MODEL_PATH to
    point to a fine-tuned model (see scripts/train_yolov8.py).
    """

    def __init__(self):
        model_path = os.environ.get("YOLO_MODEL_PATH", "yolov8n.pt")
        if not os.path.exists(model_path):
            # Try common locations
            for fallback in ["backend/yolov8n.pt", "models/yolov8n.pt"]:
                if os.path.exists(fallback):
                    model_path = fallback
                    break

        if os.path.exists(model_path):
            self.model = YOLO(model_path)
            self.model_path = model_path
            logger.info(f"YOLOv8 model loaded: {model_path}")
        else:
            self.model = None
            self.model_path = None
            logger.error(
                f"YOLOv8 model not found at '{model_path}'. "
                "Image analysis will be unavailable."
            )

    def analyze_harvest_image(self, image_b64: str) -> dict:
        """
        Analyse a base64-encoded harvest image.

        Returns a dict with keys:
          - success (bool)
          - quality_score (float 0-100, computed from analysis)
          - anomalies_detected (bool)
          - detections (list)
          - summary (str)
          - method (str)
        """
        if not self.model:
            return {
                "success": False,
                "error": "No YOLOv8 model loaded. Cannot perform image analysis.",
                "summary": "Analysis unavailable — model not found",
            }

        try:
            # 1. Decode base64 image
            img_data = base64.b64decode(image_b64.split(",")[-1])
            img = Image.open(io.BytesIO(img_data))
            opencv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

            # 2. YOLOv8 inference
            results = self.model(opencv_img, verbose=False)

            detections = []
            for r in results:
                for box in r.boxes:
                    cls = int(box.cls[0])
                    label = self.model.names.get(cls, f"class_{cls}")
                    conf = float(box.conf[0])
                    detections.append({
                        "label": label,
                        "confidence": round(conf, 3),
                        "box": [round(x, 1) for x in box.xyxy[0].tolist()],
                    })

            # 3. Chrominance analysis (HSV) for surface defect estimation
            hsv = cv2.cvtColor(opencv_img, cv2.COLOR_BGR2HSV)

            # Red/strawberry colour mask
            mask1 = cv2.inRange(hsv, np.array([0, 70, 50]), np.array([10, 255, 255]))
            mask2 = cv2.inRange(hsv, np.array([170, 70, 50]), np.array([180, 255, 255]))
            strawberry_mask = cv2.bitwise_or(mask1, mask2)

            # Dark/brown spots (potential bruise, mold)
            dark_mask = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([180, 255, 100]))
            anomaly_mask = cv2.bitwise_and(strawberry_mask, dark_mask)

            strawberry_area = int(np.sum(strawberry_mask > 0))
            anomaly_area = int(np.sum(anomaly_mask > 0))

            # 4. Compute quality score from chrominance analysis
            anomalies_found = False
            if strawberry_area > 0:
                anomaly_ratio = (anomaly_area / strawberry_area) * 100

                if anomaly_ratio > 5:
                    # Significant surface defects detected
                    penalty = min(anomaly_ratio * 3, 70)
                    quality_score = round(max(30, 100 - penalty), 1)
                    anomalies_found = True
                    detections.append({
                        "label": "surface_bruise_or_mold",
                        "confidence": round(min(0.95, anomaly_ratio / 10), 3),
                        "box": [0, 0, img.width, img.height],
                        "anomaly_ratio_pct": round(anomaly_ratio, 2),
                    })
                else:
                    # Minimal or no surface defects
                    quality_score = round(100 - anomaly_ratio * 0.5, 1)
            else:
                # No strawberry surface detected in image
                quality_score = 50.0
                anomalies_found = True

            # 5. Build summary
            if anomalies_found and strawberry_area > 0:
                summary = (
                    f"Surface defects detected: dark/brown spots covering "
                    f"{round(anomaly_area / strawberry_area * 100, 1)}% of fruit surface."
                )
            elif strawberry_area == 0:
                summary = "No strawberry surface detected in image. Score is indeterminate."
            else:
                summary = "Good quality — no significant surface defects detected."

            logger.info(
                f"Image analysis complete | Score: {quality_score} | "
                f"Anomalies: {anomalies_found} | Detections: {len(detections)}"
            )

            return {
                "success": True,
                "quality_score": quality_score,
                "anomalies_detected": anomalies_found,
                "detections": detections,
                "summary": summary,
                "method": "yolov8_chrominance_heuristic",
                "model": os.path.basename(self.model_path),
            }

        except Exception as e:
            logger.error(f"AI Analysis Error: {e}")
            return {
                "success": False,
                "error": str(e),
                "summary": "Image analysis failed due to processing error",
            }


ai_service = AIService()
