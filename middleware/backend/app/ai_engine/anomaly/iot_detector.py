import numpy as np
from sklearn.ensemble import IsolationForest
import logging

class IoTAnomalyDetector:
    """
    F3.3: Détection d'anomalies temporelles
    Détection de ruptures de chaîne du froid via Isolation Forest.
    """
    def __init__(self):
        self.model = IsolationForest(contamination=0.05, random_state=42)

    def detect_temperature_anomaly(self, temperatures: list):
        """
        Détecte si une série de températures IoT contient des anomalies.
        """
        data = np.array(temperatures).reshape(-1, 1)
        self.model.fit(data)
        preds = self.model.predict(data) # -1 pour anomalie, 1 pour normal
        
        anomalies_indices = np.where(preds == -1)[0]
        return {
            "has_anomaly": len(anomalies_indices) > 0,
            "anomaly_count": len(anomalies_indices),
            "indices": anomalies_indices.tolist()
        }

if __name__ == "__main__":
    detector = IoTAnomalyDetector()
    # 5.0°C est normal pour les fraises, 25.0°C est une anomalie (rupture chaine froid)
    temps = [4.5, 4.8, 5.0, 5.2, 4.9, 25.0, 24.5, 5.1, 4.8]
    print(detector.detect_temperature_anomaly(temps))
