import json
import csv
import io
import xml.etree.ElementTree as ET
from pyld import jsonld
from rdflib import Graph, URIRef, Literal, Namespace
from typing import Any, Dict

class DataAdapter:
    """
    F1.4: Data Adapters
    Convertit des formats hétérogènes (JSON-LD, XML, CSV) en format interne ou RDF.
    """
    
    @staticmethod
    def from_jsonld(data: str) -> Dict[str, Any]:
        """Convertit du JSON-LD en dictionnaire Python simplifié (compacté)"""
        expanded = jsonld.expand(json.loads(data))
        # Pour simplifier, on retourne juste le premier objet s'il existe
        return expanded[0] if expanded else {}

    @staticmethod
    def from_xml(xml_data: str) -> Dict[str, Any]:
        """Convertit du XML en dictionnaire plat"""
        root = ET.fromstring(xml_data)
        result = {}
        for child in root:
            result[child.tag] = child.text
        return result

    @staticmethod
    def from_csv(csv_data: str) -> list:
        """Convertit du CSV en liste de dictionnaires"""
        f = io.StringIO(csv_data)
        reader = csv.DictReader(f)
        return list(reader)

    @staticmethod
    def to_rdf(data: Dict[str, Any], namespace: Namespace) -> Graph:
        """Helper générique pour convertir un dict plat en RDF simple"""
        g = Graph()
        subject = URIRef(namespace["raw_data_" + str(hash(json.dumps(data)))[:8]])
        for key, value in data.items():
            g.add((subject, namespace[key], Literal(value)))
        return g

if __name__ == "__main__":
    # Test CSV
    csv_input = "batch_id,farm_name,region\nSTW-001,Ferme A,Rabat"
    print("CSV to List:", DataAdapter.from_csv(csv_input))

    # Test XML
    xml_input = "<harvest><batch_id>STW-002</batch_id><farm_name>Ferme B</farm_name></harvest>"
    print("XML to Dict:", DataAdapter.from_xml(xml_input))
