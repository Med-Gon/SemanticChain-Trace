import pytest
from rdflib import RDF, OWL, RDFS, URIRef
from app.bridge.reasoner import SemanticReasoner

def test_transitive_location(empty_graph):
    reasoner = SemanticReasoner(empty_graph)
    
    # Declare locatedAt as transitive (optional, rule works by name matching)
    empty_graph.add((reasoner.CORE.locatedAt, RDF.type, OWL.TransitiveProperty))
    
    # Facts: Batch -> Container -> Port
    batch = URIRef("http://trace.com/strawberry#B1")
    container = URIRef("http://trace.com/strawberry#C1")
    port = URIRef("http://trace.com/strawberry#P1")
    
    empty_graph.add((batch, reasoner.CORE.locatedAt, container))
    empty_graph.add((container, reasoner.CORE.locatedAt, port))
    
    # Run reasoner
    inferences = reasoner.run_all()
    
    assert inferences["total_inferred"] >= 1
    assert (batch, reasoner.CORE.locatedAt, port) in empty_graph

def test_subclass_inheritance(empty_graph):
    reasoner = SemanticReasoner(empty_graph)
    
    # Hierarchy: MoroccanStrawberry -> Product
    strawberry_class = reasoner.DOMAIN.MoroccanStrawberry
    product_class = reasoner.CORE.Product
    empty_graph.add((strawberry_class, RDFS.subClassOf, product_class))
    
    # Fact: Batch has type MoroccanStrawberry
    batch = URIRef("http://trace.com/strawberry#B1")
    empty_graph.add((batch, RDF.type, strawberry_class))
    
    # Run reasoner
    reasoner.run_all()
    
    assert (batch, RDF.type, product_class) in empty_graph

def test_domain_range_deduction(empty_graph):
    reasoner = SemanticReasoner(empty_graph)
    
    # Define property parameters
    produced_by = reasoner.STRAWBERRY.producedBy
    batch_class = reasoner.STRAWBERRY.StrawberryBatch
    farm_class = reasoner.STRAWBERRY.MoroccanFarm
    
    empty_graph.add((produced_by, RDFS.domain, batch_class))
    empty_graph.add((produced_by, RDFS.range, farm_class))
    
    # Fact: B1 producedBy Farm_A
    batch = URIRef("http://trace.com/strawberry#B1")
    farm = URIRef("http://trace.com/strawberry#Farm_A")
    empty_graph.add((batch, produced_by, farm))
    
    # Run reasoner
    reasoner.run_all()
    
    assert (batch, RDF.type, batch_class) in empty_graph
    assert (farm, RDF.type, farm_class) in empty_graph

def test_inverse_property(empty_graph):
    reasoner = SemanticReasoner(empty_graph)
    
    # Rule: involves inverseOf involvedIn
    involves = reasoner.CORE.involves
    involved_in = reasoner.CORE.involvedIn
    empty_graph.add((involves, OWL.inverseOf, involved_in))
    
    # Fact: Event involves Batch
    event = URIRef("http://trace.com/strawberry#E1")
    batch = URIRef("http://trace.com/strawberry#B1")
    empty_graph.add((event, involves, batch))
    
    # Run reasoner
    reasoner.run_all()
    
    assert (batch, involved_in, event) in empty_graph
