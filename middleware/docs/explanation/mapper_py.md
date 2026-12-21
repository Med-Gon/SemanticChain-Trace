# Explication Ligne par Ligne : `backend/app/bridge/mapper.py`

Hada hwa l-code Python li kiy-trjem l-data l'format RDF.

| Ligne | Code | Explication (Darija/Français) |
| :--- | :--- | :--- |
| **1** | `from rdflib import ...` | Importation dial l-bibliothèque "rdflib". Hadi hiya l-motor li kishayeb l-Knowledge Graphs. |
| **3** | `import datetime` | Bash n-qderou n-zidou l-waqt dial l-recólte. |
| **6-8** | `STW/EPCIS/SCHEMA = Namespace(...)` | Hna kan-biynou le-Namespaces li khdemna bihom f'l'ontologie. Khasshom y-kounou bhal bhal bash y-t-fahmou. |
| **10** | `class SemanticMapper:` | Creátion dial l-classe li ghadi t-dir l-khidma dial l'mapping (Traduction sémantique). |
| **11** | `def __init__(self):` | L'Initialisation. Kolla merra kat-creyi mapper jadid, kiy-bda b'Graph khawi. |
| **12** | `self.g = Graph()` | `self.g` hwa l-container (l-basta) fin ghadi n-hotto l-triplets RDF. |
| **13-15** | `self.g.bind(...)` | Hna kan-bind-iw (kan-rebtou) les préfixes bash l-output y-koun Turtle s-shir o m-qadd. |
| **17** | `def map_harvest_event(...)` | Had l-fonction kat-akhod Data (JSON) dial r-recolte o kat-rejja' RDF. |
| **28** | `batch_uri = URIRef(...)` | Kan-creyiw l'identifiant unique dial l-Batch f'l'alam sémantique. |
| **33** | `self.g.add((batch_uri, RDF.type, STW.StrawberryBatch))` | **Triplet 1** : "Had l-batch rah `StrawberryBatch`" (Sujet, Prédicat, Objet). |
| **35** | `self.g.add((batch_uri, STW.brixValue, Literal(...)))` | **Triplet 2** : Kan-zidou l-ma'loumat dial l-Brix f-l-batch. |
| **36** | `self.g.add((batch_uri, STW.producedBy, farm_uri))` | **Triplet 3** : Kan-rbetbou l-batch m'a l-ferme li sda'tou. |
| **46** | `return self.g.serialize(...)` | F-l-lekher, kan-rejjou l-Graph kamel 'la shakl texte (format Turtle). |
| **49-59** | `if __name__ == "__main__":` | Hada ghir wahed l-test bash n-shoufou wash l-code khdam bla ma n-khdmou l-API. |
