import logging
from rdflib import Graph, Namespace, RDF, OWL, RDFS, URIRef

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SemanticReasoner:
    """
    F2.5: Semantic OWL RL Subset Reasoner
    =====================================
    Executes native semantic inferences on the Knowledge Graph.
    
    This is an OWL RL Rule-based forward-chaining agent. It implements 
    a subset of the W3C OWL 2 RL profile rules tailored specifically 
    for supply chain traceability structures:
    
    Rules Supported:
    1. **Transitive Property Inference (prp-trp)**:
       (?x core:locatedAt ?y) ^ (?y core:locatedAt ?z) -> (?x core:locatedAt ?z)
       
    2. **Subclass Inheritance (cax-sco)**:
       (?class rdfs:subClassOf ?superClass) ^ (?x rdf:type ?class) -> (?x rdf:type ?superClass)
       
    3. **Domain & Range Inferences (prp-dom & prp-rng)**:
       (?prop rdfs:domain ?domain) ^ (?x ?prop ?y) -> (?x rdf:type ?domain)
       (?prop rdfs:range ?range) ^ (?x ?prop ?y) -> (?y rdf:type ?range)
       
    4. **Equivalent Class Inferences (cax-eqc1 & cax-eqc2)**:
       (?c1 owl:equivalentClass ?c2) ^ (?x rdf:type ?c1) -> (?x rdf:type ?c2)
       
    5. **Inverse Property Inference (prp-inv)**:
       (?p1 owl:inverseOf ?p2) ^ (?x ?p1 ?y) -> (?y ?p2 ?x)
    """
    
    def __init__(self, graph: Graph):
        self.g = graph
        # Namespaces
        self.CORE = Namespace("http://semanticchain-trace.com/ontology/core#")
        self.DOMAIN = Namespace("http://semanticchain-trace.com/ontology/strawberry-domain#")
        self.STRAWBERRY = Namespace("http://semanticchain-trace.com/ontology/strawberry#")
        
        # Bindings
        self.g.bind("core", self.CORE)
        self.g.bind("domain", self.DOMAIN)
        self.g.bind("strawberry", self.STRAWBERRY)

    def infer_transitive_location(self) -> int:
        """Rule prp-trp: Transitive propagation of locatedAt."""
        query = f"""
        PREFIX core: <{self.CORE}>
        SELECT ?x ?z
        WHERE {{
            ?x core:locatedAt ?y .
            ?y core:locatedAt ?z .
            FILTER (?x != ?z)
            FILTER NOT EXISTS {{ ?x core:locatedAt ?z }}
        }}
        """
        results = self.g.query(query)
        inferred = 0
        for row in results:
            self.g.add((row.x, self.CORE.locatedAt, row.z))
            inferred += 1
            logger.info(f"[Inferred Transitive] {row.x} locatedAt {row.z}")
        return inferred

    def infer_subclass_inheritance(self) -> int:
        """Rule cax-sco: Propagates subclass typing hierarchy."""
        query = """
        SELECT ?x ?super
        WHERE {
            ?x a ?class .
            ?class rdfs:subClassOf+ ?super .
            FILTER NOT EXISTS { ?x a ?super }
        }
        """
        results = self.g.query(query)
        inferred = 0
        for row in results:
            self.g.add((row.x, RDF.type, row.super))
            inferred += 1
            logger.info(f"[Inferred Subclass] {row.x} a {row.super}")
        return inferred

    def infer_domain_range(self) -> int:
        """Rules prp-dom & prp-rng: Derives subject/object types from properties."""
        inferred = 0
        
        # Domain check
        query_dom = """
        SELECT ?x ?domain
        WHERE {
            ?prop rdfs:domain ?domain .
            ?x ?prop ?y .
            FILTER NOT EXISTS { ?x a ?domain }
        }
        """
        for row in self.g.query(query_dom):
            self.g.add((row.x, RDF.type, row.domain))
            inferred += 1
            logger.info(f"[Inferred Domain] {row.x} typed as {row.domain}")
            
        # Range check
        query_rng = """
        SELECT ?y ?range
        WHERE {
            ?prop rdfs:range ?range .
            ?x ?prop ?y .
            FILTER NOT EXISTS { ?y a ?range }
        }
        """
        for row in self.g.query(query_rng):
            self.g.add((row.y, RDF.type, row.range))
            inferred += 1
            logger.info(f"[Inferred Range] {row.y} typed as {row.range}")
            
        return inferred

    def infer_equivalent_classes(self) -> int:
        """Rules cax-eqc: Align classes mapped via owl:equivalentClass."""
        query = """
        SELECT ?x ?eqClass
        WHERE {
            ?x a ?class .
            { ?class owl:equivalentClass ?eqClass }
            UNION
            { ?eqClass owl:equivalentClass ?class }
            FILTER NOT EXISTS { ?x a ?eqClass }
        }
        """
        results = self.g.query(query)
        inferred = 0
        for row in results:
            self.g.add((row.x, RDF.type, row.eqClass))
            inferred += 1
            logger.info(f"[Inferred EquivalentClass] {row.x} type aligned to {row.eqClass}")
        return inferred

    def infer_inverse_properties(self) -> int:
        """Rule prp-inv: Derives inverse property assertions."""
        query = """
        SELECT ?x ?prop2 ?y
        WHERE {
            ?prop1 owl:inverseOf ?prop2 .
            ?x ?prop1 ?y .
            FILTER NOT EXISTS { ?y ?prop2 ?x }
        }
        """
        results = self.g.query(query)
        inferred = 0
        for row in results:
            self.g.add((row.y, row.prop2, row.x))
            inferred += 1
            logger.info(f"[Inferred Inverse] {row.y} {row.prop2} {row.x}")
        return inferred

    def run_all(self) -> dict:
        """
        Runs all inference engines iteratively until no new triplets are found.
        """
        iteration = 0
        total_inferred = 0
        inferences_detail = {}
        
        while True:
            iteration += 1
            inferred_this_round = 0
            
            t_loc = self.infer_transitive_location()
            s_class = self.infer_subclass_inheritance()
            dom_rng = self.infer_domain_range()
            eq_class = self.infer_equivalent_classes()
            inv_prop = self.infer_inverse_properties()
            
            inferred_this_round = t_loc + s_class + dom_rng + eq_class + inv_prop
            
            # Aggregate details
            inferences_detail["transitive_location"] = inferences_detail.get("transitive_location", 0) + t_loc
            inferences_detail["subclass_inheritance"] = inferences_detail.get("subclass_inheritance", 0) + s_class
            inferences_detail["domain_range"] = inferences_detail.get("domain_range", 0) + dom_rng
            inferences_detail["equivalent_class"] = inferences_detail.get("equivalent_class", 0) + eq_class
            inferences_detail["inverse_properties"] = inferences_detail.get("inverse_properties", 0) + inv_prop
            
            total_inferred += inferred_this_round
            
            if inferred_this_round == 0 or iteration > 5:
                break
                
        logger.info(f"Reasoner finished execution. Total inferred triplets: {total_inferred} over {iteration} iteration(s).")
        return {
            "total_inferred": total_inferred,
            "iterations": iteration,
            "details": inferences_detail
        }

if __name__ == "__main__":
    # Self-test code validating the rule engine
    g = Graph()
    reasoner = SemanticReasoner(g)
    
    # 1. Establish Ontological rules
    g.add((reasoner.CORE.locatedAt, RDF.type, OWL.TransitiveProperty))
    g.add((reasoner.DOMAIN.MoroccanStrawberry, RDFS.subClassOf, reasoner.CORE.Product))
    g.add((reasoner.STRAWBERRY.producedBy, RDFS.domain, reasoner.STRAWBERRY.StrawberryBatch))
    g.add((reasoner.STRAWBERRY.producedBy, RDFS.range, reasoner.STRAWBERRY.MoroccanFarm))
    g.add((reasoner.DOMAIN.FermeAgricole, owl_eq := OWL.equivalentClass, reasoner.STRAWBERRY.MoroccanFarm))
    g.add((reasoner.CORE.involvedIn, OWL.inverseOf, reasoner.CORE.involves))
    
    # 2. Establish Facts
    fraise_batch = URIRef("http://trace.com/strawberry#STW-001")
    farm_loc = URIRef("http://trace.com/strawberry#Farm_Larache")
    container = URIRef("http://trace.com/strawberry#Container_A")
    port = URIRef("http://trace.com/strawberry#Port_Tanger")
    
    g.add((fraise_batch, RDF.type, reasoner.DOMAIN.MoroccanStrawberry))
    g.add((fraise_batch, reasoner.STRAWBERRY.producedBy, farm_loc))
    g.add((fraise_batch, reasoner.CORE.locatedAt, container))
    g.add((container, reasoner.CORE.locatedAt, port))
    g.add((URIRef("http://trace.com/strawberry#Event_XYZ"), reasoner.CORE.involves, fraise_batch))
    
    # 3. Trigger reasoner
    results = reasoner.run_all()
    print(f"Reasoner Inferred Results:\n{results}")
    
    # Validation checks
    assert (fraise_batch, reasoner.CORE.locatedAt, port) in g, "Failed Transitive location check"
    assert (fraise_batch, RDF.type, reasoner.CORE.Product) in g, "Failed subclass extraction check"
    assert (fraise_batch, RDF.type, reasoner.STRAWBERRY.StrawberryBatch) in g, "Failed Domain extraction check"
    assert (farm_loc, RDF.type, reasoner.STRAWBERRY.MoroccanFarm) in g, "Failed Range extraction check"
    assert (fraise_batch, reasoner.CORE.involvedIn, URIRef("http://trace.com/strawberry#Event_XYZ")) in g, "Failed Inverse assertion check"
    print("SUCCESS: OWL RL Subset Reasoner passed validation checks!")
