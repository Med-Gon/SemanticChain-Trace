import yaml
import os
from pydantic import BaseModel
from typing import Dict

class DomainConfig(BaseModel):
    name: str
    ontology_file: str
    ai_thresholds: Dict[str, float]
    export_rules: Dict[str, bool]

class ConfigManager:
    """
    F6.5: Gestion des configurations par domaine.
    Charge dynamiquement les règles métier depuis des fichiers YAML.
    """
    def __init__(self, config_path: str = "config/strawberry.yaml"):
        self.config_path = config_path
        self.config = self.load_config()

    def load_config(self):
        if not os.path.exists(self.config_path):
            # Default config if file missing
            return {
                "name": "Moroccan Strawberry",
                "ai_thresholds": {"brix_min": 7.5, "quality_min": 80.0},
                "export_rules": {"require_vc": True}
            }
        
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def get_threshold(self, key: str):
        return self.config.get("ai_thresholds", {}).get(key)
