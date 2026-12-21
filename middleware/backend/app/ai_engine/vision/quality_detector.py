import os
import logging
from ultralytics import YOLO
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Strawberry defect class labels used by the fine-tuned model.
# These correspond to the classes defined in the training dataset YAML.
# When using the pre-trained COCO model (yolov8n.pt), these labels are NOT
# available — the detector falls back to a chrominance-based heuristic.
# ---------------------------------------------------------------------------
DISEASE_CLASSES = {
    "healthy": 1.0,
    "angular_leafspot": 0.3,
    "anthracnose_fruit_rot": 0.1,
    "blossom_blight": 0.2,
    "gray_mold": 0.1,
    "leaf_spot": 0.4,
    "powdery_mildew_fruit": 0.2,
    "powdery_mildew_leaf": 0.5,
}


class StrawberryQualityDetector:
    """
    F3.1: Computer Vision — Quality Audit

    Analyses strawberry images to compute a quality score.

    Modes of operation
    ------------------
    1. **Fine-tuned model available** (e.g. ``best.pt`` from training):
       Runs YOLOv8 inference and computes quality score from detected
       disease classes weighted by severity.

    2. **Pre-trained COCO model** (``yolov8n.pt``):
       Runs YOLOv8 for generic object detection, then applies a
       chrominance-based (HSV) heuristic to estimate surface defects.
       This mode is clearly logged as *heuristic*.

    3. **No model / no image**:
       Raises an informative error — no mock scores are returned.
    """

    # Paths searched in order for a fine-tuned model
    FINETUNED_PATHS = [
        "models/best.pt",
        "models/strawberry_yolov8s.pt",
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "models", "best.pt"),
    ]

    def __init__(self, model_path: str = None):
        self.is_finetuned = False
        self.model = None
        self.model_path = model_path

        resolved = self._resolve_model_path(model_path)
        if resolved:
            self.model = YOLO(resolved)
            self.model_path = resolved
            # Check if this is a fine-tuned model by inspecting class names
            model_classes = getattr(self.model, "names", {})
            if any(c in str(model_classes).lower() for c in ["healthy", "mold", "rot", "blight", "leafspot"]):
                self.is_finetuned = True
                logger.info(f"Fine-tuned strawberry model loaded: {resolved}")
            else:
                logger.warning(
                    f"Pre-trained COCO model loaded: {resolved}. "
                    "Quality scores will use chrominance heuristic. "
                    "For disease-specific detection, provide a fine-tuned model. "
                    "See scripts/train_yolov8.py for training instructions."
                )
        else:
            logger.error(
                "No YOLOv8 model found. Quality analysis is unavailable. "
                "Download yolov8n.pt or provide a fine-tuned model."
            )

    def _resolve_model_path(self, explicit_path: str = None) -> str | None:
        """Search for a usable model file, preferring fine-tuned weights."""
        if explicit_path and os.path.exists(explicit_path):
            return explicit_path

        # Try fine-tuned model locations first
        for p in self.FINETUNED_PATHS:
            if os.path.exists(p):
                return p

        # Fall back to pre-trained COCO model
        fallback = os.environ.get("YOLO_MODEL_PATH", "yolov8n.pt")
        if os.path.exists(fallback):
            return fallback

        return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_image(self, image_path: str) -> dict:
        """
        Analyse a strawberry image and return a computed quality score.

        Parameters
        ----------
        image_path : str
            Path to the image file.

        Returns
        -------
        dict
            quality_score (float 0–100), defects (list), status (str),
            method (str — "finetuned_classification" | "chrominance_heuristic"),
            detections_count (int).

        Raises
        ------
        FileNotFoundError
            If *image_path* does not exist.
        RuntimeError
            If no model is loaded.
        """
        if not self.model:
            raise RuntimeError(
                "No YOLOv8 model is loaded. Cannot analyse image. "
                "Provide a valid model via YOLO_MODEL_PATH or models/ directory."
            )

        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        if self.is_finetuned:
            return self._analyze_finetuned(image_path)
        else:
            return self._analyze_heuristic(image_path)

    # ------------------------------------------------------------------
    # Private — Fine-tuned model analysis
    # ------------------------------------------------------------------

    def _analyze_finetuned(self, image_path: str) -> dict:
        """Run inference with the fine-tuned strawberry model."""
        results = self.model(image_path, verbose=False)
        detections = []
        defect_penalties = []

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = self.model.names.get(cls_id, f"class_{cls_id}").lower()
                conf = float(box.conf[0])

                detections.append({
                    "label": label,
                    "confidence": round(conf, 3),
                    "box": [round(x, 1) for x in box.xyxy[0].tolist()],
                })

                # Compute penalty based on disease severity
                severity = DISEASE_CLASSES.get(label, 0.5)
                if label != "healthy":
                    defect_penalties.append((1.0 - severity) * conf)

        # Quality score: start at 100, subtract weighted penalties
        if defect_penalties:
            total_penalty = min(sum(defect_penalties) * 100, 100)
            quality_score = round(max(0, 100 - total_penalty), 1)
        else:
            # No defects detected — high quality
            quality_score = 100.0 if detections else 95.0

        status = self._score_to_grade(quality_score)

        logger.info(
            f"[Fine-tuned] Image: {os.path.basename(image_path)} | "
            f"Score: {quality_score} | Detections: {len(detections)} | Grade: {status}"
        )

        return {
            "quality_score": quality_score,
            "defects": [d for d in detections if d["label"] != "healthy"],
            "detections_count": len(detections),
            "status": status,
            "method": "finetuned_classification",
            "model": os.path.basename(self.model_path),
        }

    # ------------------------------------------------------------------
    # Private — Chrominance heuristic (COCO model fallback)
    # ------------------------------------------------------------------

    def _analyze_heuristic(self, image_path: str) -> dict:
        """
        Heuristic quality estimation using YOLOv8 generic detection
        combined with HSV chrominance analysis for surface defect ratio.
        """
        try:
            import cv2
        except ImportError:
            raise RuntimeError("OpenCV (cv2) is required for heuristic analysis.")

        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image for analysis: {image_path}")

        # --- YOLOv8 generic detection ---
        results = self.model(image_path, verbose=False)
        yolo_detections = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = self.model.names.get(cls_id, f"class_{cls_id}")
                conf = float(box.conf[0])
                yolo_detections.append({
                    "label": label,
                    "confidence": round(conf, 3),
                    "box": [round(x, 1) for x in box.xyxy[0].tolist()],
                })

        # --- HSV chrominance analysis ---
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # Red/strawberry colour mask
        mask_lo = cv2.inRange(hsv, np.array([0, 70, 50]), np.array([10, 255, 255]))
        mask_hi = cv2.inRange(hsv, np.array([170, 70, 50]), np.array([180, 255, 255]))
        strawberry_mask = cv2.bitwise_or(mask_lo, mask_hi)

        # Dark/brown anomaly mask
        dark_mask = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([180, 255, 100]))
        anomaly_mask = cv2.bitwise_and(strawberry_mask, dark_mask)

        strawberry_area = int(np.sum(strawberry_mask > 0))
        anomaly_area = int(np.sum(anomaly_mask > 0))

        defects = []
        if strawberry_area > 0:
            anomaly_ratio = (anomaly_area / strawberry_area) * 100
            if anomaly_ratio > 5:
                penalty = min(anomaly_ratio * 3, 70)
                quality_score = round(max(30, 100 - penalty), 1)
                defects.append({
                    "label": "surface_bruise_or_mold",
                    "anomaly_ratio_pct": round(anomaly_ratio, 2),
                    "affected_pixels": anomaly_area,
                })
            else:
                quality_score = round(100 - anomaly_ratio * 0.5, 1)
        else:
            # No red area detected — cannot assess strawberry quality
            quality_score = 50.0
            defects.append({
                "label": "no_strawberry_detected",
                "note": "No red fruit surface found in image",
            })

        status = self._score_to_grade(quality_score)

        logger.info(
            f"[Heuristic] Image: {os.path.basename(image_path)} | "
            f"Score: {quality_score} | Anomaly area: {anomaly_area}/{strawberry_area}px | "
            f"Grade: {status}"
        )

        return {
            "quality_score": quality_score,
            "defects": defects,
            "detections_count": len(yolo_detections),
            "yolo_detections": yolo_detections,
            "status": status,
            "method": "chrominance_heuristic",
            "model": os.path.basename(self.model_path),
            "note": (
                "Score computed via HSV chrominance heuristic (pre-trained COCO model). "
                "For disease-specific classification, use a fine-tuned model."
            ),
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _score_to_grade(score: float) -> str:
        if score >= 90:
            return "Premium"
        elif score >= 70:
            return "Standard"
        elif score >= 50:
            return "Second_Class"
        else:
            return "Rejected"


if __name__ == "__main__":
    detector = StrawberryQualityDetector()
    try:
        result = detector.analyze_image("test_strawberry.jpg")
        import json
        print(json.dumps(result, indent=2))
    except (FileNotFoundError, RuntimeError) as e:
        print(f"Error: {e}")
