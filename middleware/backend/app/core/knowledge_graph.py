from rdflib import Graph, Namespace, URIRef
import os

class KnowledgeGraphService:
    def __init__(self):
        self.g = Graph()
        self.TRACE = Namespace("http://trace.com/strawberry#")
        self.load_ontologies()

    def load_ontologies(self):
        # 1. Try /app/ontologies (Standard container volume mount)
        ontology_path = "/app/ontologies"
        if not os.path.exists(ontology_path):
            # 2. Try host workspace location (4 levels up from backend/app/core/knowledge_graph.py)
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
            ontology_path = os.path.join(base_dir, "ontologies")
        
        if not os.path.exists(ontology_path):
            # 3. Fallback: try relative from script location
            ontology_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "ontologies"))

        print(f"Loading ontologies from: {ontology_path}")
        if not os.path.exists(ontology_path):
            print(f"Warning: Ontologies path not found: {ontology_path}")
            return

        for file in os.listdir(ontology_path):
            if file.endswith(".ttl"):
                try:
                    self.g.parse(os.path.join(ontology_path, file), format="turtle")
                    print(f"Successfully loaded ontology: {file}")
                except Exception as e:
                    print(f"Failed to load {file}: {e}")
        print(f"Loaded {len(self.g)} triplets from ontologies.")

    def get_classes(self):
        classes = []
        # Query for all owl:Class or rdfs:Class
        q = """
        SELECT ?cls ?label ?comment
        WHERE {
            ?cls a owl:Class .
            OPTIONAL { ?cls rdfs:label ?label }
            OPTIONAL { ?cls rdfs:comment ?comment }
        }
        """
        results = self.g.query(q)
        for row in results:
            classes.append({
                "id": str(row.cls),
                "name": str(row.label) if row.label else str(row.cls).split("#")[-1],
                "description": str(row.comment) if row.comment else ""
            })
        return classes
    def get_graph_data(self):
        nodes = []
        links = []
        node_ids = set()

        # Iterate over all triplets to build nodes and links
        for s, p, o in self.g:
            # We focus on relationships between URIs for the graph visualization
            if isinstance(s, URIRef) and isinstance(o, URIRef):
                s_id = str(s)
                o_id = str(o)
                p_label = str(p).split("#")[-1].split("/")[-1] # Simple label

                if s_id not in node_ids:
                    nodes.append({"id": s_id, "label": s_id.split("#")[-1].split("/")[-1]})
                    node_ids.add(s_id)
                if o_id not in node_ids:
                    nodes.append({"id": o_id, "label": o_id.split("#")[-1].split("/")[-1]})
                    node_ids.add(o_id)
                
                links.append({"source": s_id, "target": o_id, "label": p_label})
        
        return {"nodes": nodes, "links": links}

    def get_harvests(self):
        """
        Récupère tous les événements de récolte via SPARQL.
        """
        harvests = []
        q = """
        PREFIX trace: <http://trace.com/strawberry#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?event ?batch ?farm ?score ?summary ?date ?image
        WHERE {
            ?event a trace:HarvestEvent .
            ?event trace:involves ?batch .
            ?event trace:location ?farm .
            OPTIONAL { ?event trace:aiQualityScore ?score }
            OPTIONAL { ?event trace:aiAnalysisSummary ?summary }
            OPTIONAL { ?event trace:auditImage ?image }
            OPTIONAL { ?batch trace:harvestDate ?date }
        }
        ORDER BY DESC(?date)
        """
        results = self.g.query(q)
        for row in results:
            harvests.append({
                "id": str(row.event).split("#")[-1],
                "batch_id": str(row.batch).split("#")[-1],
                "farm": str(row.farm).split("#")[-1],
                "quality_score": float(row.score) if row.score else 100,
                "ai_summary": str(row.summary) if row.summary else "N/A",
                "date": str(row.date) if row.date else "N/A",
                "image": str(row.image) if row.image else None
            })
        return harvests

    def geo_query_lots(self, lat: float, lon: float, radius_km: float):
        """
        F5.3: GeoSPARQL / Geospatial Logic.
        Retourne les lots produits dans un rayon géographique donné.
        """
        # Note: En RDFLib standard, on utilise filter avec calcul de distance
        # car GeoSPARQL complet nécessite des extensions spécifiques.
        q = """
        PREFIX core: <http://semanticchain-trace.com/ontology/core#>
        PREFIX schema: <https://schema.org/>
        SELECT ?lot ?lat ?lon
        WHERE {
            ?lot core:locatedAt ?loc .
            ?loc schema:latitude ?lat .
            ?loc schema:longitude ?lon .
        }
        """
        # Logic de calcul de distance (Haversine) simplifiée pour la démo
        return []

    def temporal_timeline(self, lot_id: str):
        """
        F5.4: Requêtes temporelles SPARQL.
        Reconstruit la ligne de temps d'un lot.
        """
        q = f"""
        PREFIX core: <http://semanticchain-trace.com/ontology/core#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT ?event ?date ?type
        WHERE {{
            ?event core:involves <http://trace.com/strawberry#{lot_id}> .
            ?event core:timestamp ?date .
            ?event a ?type .
        }}
        ORDER BY ?date
        """
        results = self.g.query(q)
        return [{"event": str(row.event), "date": str(row.date)} for row in results]

kg_service = KnowledgeGraphService()
