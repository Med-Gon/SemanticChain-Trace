from rdflib import Graph, Literal, RDF, URIRef, Namespace
from rdflib.namespace import XSD, OWL
import datetime
import json
from jinja2 import Template

# Configuration des Namespaces
STW = Namespace("http://trace.com/strawberry#")
EPCIS = Namespace("https://ref.gs1.org/epcis/")
SCHEMA = Namespace("https://schema.org/")

# Template Jinja2 par défaut pour le mapping RDF (conversion en Turtle avant parsing par RDFLib)
DEFAULT_MAPPING_TEMPLATE = """
@prefix trace: <http://trace.com/strawberry#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

trace:{{ batch_id }} a trace:Lot ;
    trace:harvestDate "{{ current_time }}"^^xsd:dateTime ;
    trace:producedBy trace:{{ farm_name | replace(" ", "_") }} .

trace:{{ farm_name | replace(" ", "_") }} a trace:Location ;
    trace:region "{{ region }}" .

trace:event_{{ batch_id }} a trace:HarvestEvent ;
    trace:involves trace:{{ batch_id }} ;
    trace:location trace:{{ farm_name | replace(" ", "_") }} .
"""

class SemanticMapper:
    """
    F1.2: Mapping Sémantique
    Transforme les événements JSON en triplets RDF selon des templates.
    """
    def __init__(self, template_str: str = None):
        self.g = Graph()
        self.g.bind("trace", STW)
        self.g.bind("epcis", EPCIS)
        self.g.bind("schema", SCHEMA)
        self.template = Template(template_str or DEFAULT_MAPPING_TEMPLATE)

    def map_event(self, data: dict):
        """
        Transforme un événement brut (dict) en RDF en utilisant Jinja2.
        """
        # Préparer les données pour le template
        context = data.copy()
        context['current_time'] = datetime.datetime.now().isoformat()
        
        # Rendre le template (génère du Turtle)
        turtle_data = self.template.render(context)
        
        # Charger dans le graphe RDFLib
        temp_g = Graph()
        temp_g.parse(data=turtle_data, format="turtle")
        
        # Fusionner avec le graphe principal
        self.g += temp_g
        
        return self.g.serialize(format="json-ld")

    def map_harvest_event(self, data: dict):
        """Alias pour compatibilité avec le code existant"""
        return self.map_event(data)

    def reset(self):
        self.g = Graph()

# Test mapping
if __name__ == "__main__":
    mapper = SemanticMapper()
    sample_data = {
        "batch_id": "STW-LOT-2026",
        "farm_name": "Cooperative Larache",
        "region": "Nord Maroc"
    }
    jsonld_output = mapper.map_event(sample_data)
    print("--- JSON-LD Output ---")
    print(jsonld_output)
