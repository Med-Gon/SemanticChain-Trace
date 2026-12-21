"""EPCIS/PROV-aligned semantic mapping and SHACL validation (Semantic Bridge).

map_harvest() turns a harvest record into an RDF graph that uses the
project ontologies (core-epcis.ttl, strawberry.ttl), GS1 EPCIS 2.0 / CBV
terms for the event and PROV-O for attribution. validate() checks the
mapped graph against SHACL shapes with pySHACL; its result feeds the
bridge component C_br of the composite trust score.
"""
from __future__ import annotations

import re

from pyshacl import validate as _shacl_validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import PROV, RDF, XSD

CORE = Namespace("http://semanticchain-trace.com/ontology/core#")
SW = Namespace("http://semanticchain-trace.com/ontology/strawberry#")
EPCIS = Namespace("https://ref.gs1.org/epcis/")
CBV = Namespace("https://ref.gs1.org/cbv/")
DATA = Namespace("http://semanticchain-trace.com/data/")

SHAPES_TTL = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix epcis: <https://ref.gs1.org/epcis/> .
@prefix core: <http://semanticchain-trace.com/ontology/core#> .
@prefix sw: <http://semanticchain-trace.com/ontology/strawberry#> .
@prefix sct: <http://semanticchain-trace.com/shapes#> .

sct:LotShape a sh:NodeShape ;
  sh:targetClass core:Lot ;
  sh:property [ sh:path sw:producedBy ; sh:minCount 1 ; sh:maxCount 1 ;
                sh:class sw:MoroccanFarm ] ;
  sh:property [ sh:path sw:harvestDate ; sh:minCount 1 ;
                sh:datatype xsd:dateTime ] ;
  sh:property [ sh:path sw:brixValue ; sh:minCount 1 ; sh:maxCount 1 ;
                sh:datatype xsd:decimal ;
                sh:minInclusive 0.0 ; sh:maxInclusive 32.0 ] ;
  sh:property [ sh:path sw:aiQualityScore ; sh:maxCount 1 ;
                sh:datatype xsd:decimal ;
                sh:minInclusive 0.0 ; sh:maxInclusive 100.0 ] .

sct:FarmShape a sh:NodeShape ;
  sh:targetClass sw:MoroccanFarm ;
  sh:property [ sh:path sw:regionOrigin ; sh:minCount 1 ;
                sh:datatype xsd:string ; sh:minLength 1 ] .

sct:EventShape a sh:NodeShape ;
  sh:targetClass epcis:ObjectEvent ;
  sh:property [ sh:path epcis:eventTime ; sh:minCount 1 ;
                sh:datatype xsd:dateTime ] ;
  sh:property [ sh:path epcis:bizStep ; sh:minCount 1 ] ;
  sh:property [ sh:path epcis:bizLocation ; sh:minCount 1 ] ;
  sh:property [ sh:path prov:wasAttributedTo ; sh:minCount 1 ] .
"""

_SHAPES = Graph().parse(data=SHAPES_TTL, format="turtle")


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(text)).strip("_") or "unknown"


def map_harvest(rec: dict, event_time: str) -> Graph:
    g = Graph()
    for p, ns in (("core", CORE), ("sw", SW), ("epcis", EPCIS),
                  ("cbv", CBV), ("prov", PROV), ("d", DATA)):
        g.bind(p, ns)
    lot = DATA[f"lot/{_slug(rec.get('batch_id', ''))}"]
    ev = DATA[f"event/harvest/{_slug(rec.get('batch_id', ''))}"]
    farm = DATA[f"farm/{_slug(rec.get('farm_name', ''))}"] \
        if rec.get("farm_name") else None

    g.add((lot, RDF.type, CORE.Lot))
    g.add((lot, RDF.type, SW.StrawberryBatch))
    g.add((lot, SW.harvestDate, Literal(event_time, datatype=XSD.dateTime)))
    if rec.get("brix") is not None:
        g.add((lot, SW.brixValue, Literal(str(rec["brix"]), datatype=XSD.decimal)))
    if rec.get("variety"):
        g.add((lot, SW.hasVariety, DATA[f"variety/{_slug(rec['variety'])}"]))
    if rec.get("ai_quality_score") is not None:
        g.add((lot, SW.aiQualityScore,
               Literal(str(rec["ai_quality_score"]), datatype=XSD.decimal)))
    if farm is not None:
        g.add((lot, SW.producedBy, farm))
        g.add((farm, RDF.type, SW.MoroccanFarm))
        g.add((farm, RDF.type, CORE.Location))
        if rec.get("region"):
            g.add((farm, SW.regionOrigin, Literal(rec["region"], datatype=XSD.string)))

    g.add((ev, RDF.type, EPCIS.ObjectEvent))
    g.add((ev, RDF.type, CORE.Event))
    g.add((ev, EPCIS.action, Literal("ADD")))
    g.add((ev, EPCIS.bizStep, CBV["BizStep-commissioning"]))
    g.add((ev, EPCIS.eventTime, Literal(event_time, datatype=XSD.dateTime)))
    g.add((lot, CORE.involvedIn, ev))
    if farm is not None:
        g.add((ev, EPCIS.bizLocation, farm))
        g.add((ev, PROV.wasAttributedTo, farm))
    return g


def validate(g: Graph) -> tuple[bool, int, str]:
    conforms, _, text = _shacl_validate(g, shacl_graph=_SHAPES,
                                        inference="none", advanced=False)
    n = text.count("Constraint Violation")
    return bool(conforms), n, text
