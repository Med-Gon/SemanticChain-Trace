import logging
from rdflib import Graph, Namespace

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SparqlRuleEngine:
    """
    F2.6: Règles SPARQL CONSTRUCT
    Détecte automatiquement les violations ou génère de nouvelles structures.
    """
    def __init__(self, graph: Graph):
        self.g = graph

    def detect_violations(self):
        """
        Exemple : Détecter les lots exportables qui ne respectent pas le taux de Brix minimum (> 7.0).
        Génère des triplets de type Violation.
        """
        logger.info("Running SPARQL CONSTRUCT: Quality Violations...")
        
        query = """
        PREFIX core: <http://semanticchain-trace.com/ontology/core#>
        PREFIX domain: <http://semanticchain-trace.com/ontology/strawberry-domain#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

        CONSTRUCT {
            ?lot a domain:QualityViolation ;
                 domain:reason "Brix level too low for export" ;
                 domain:severity "High" .
        }
        WHERE {
            ?lot a domain:StrawberryLot .
            ?lot domain:brixLevel ?brix .
            ?lot domain:isExportable "true"^^xsd:boolean .
            FILTER(?brix < 7.0)
        }
        """
        
        violation_graph = self.g.query(query).graph
        inferred_violations = len(violation_graph)
        
        if inferred_violations > 0:
            self.g += violation_graph
            logger.warning(f"Detected {inferred_violations} quality violations!")
            
        return inferred_violations

if __name__ == "__main__":
    # Test
    from rdflib import URIRef, Literal, RDF
    from rdflib.namespace import XSD
    g = Graph()
    DOMAIN = Namespace("http://semanticchain-trace.com/ontology/strawberry-domain#")
    CORE = Namespace("http://semanticchain-trace.com/ontology/core#")
    
    # Lot non conforme pour l'export (Brix 6.5 < 7.0)
    lot = URIRef(DOMAIN.Lot_B_mauvais)
    g.add((lot, RDF.type, DOMAIN.StrawberryLot))
    g.add((lot, DOMAIN.brixLevel, Literal(6.5, datatype=XSD.float)))
    g.add((lot, DOMAIN.isExportable, Literal(True, datatype=XSD.boolean)))
    
    engine = SparqlRuleEngine(g)
    violations = engine.detect_violations()
    print(f"Violations détectées : {violations}")
