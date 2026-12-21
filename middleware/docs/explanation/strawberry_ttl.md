# Explication Ligne par Ligne : `ontologies/strawberry.ttl`

Hada hwa l-fichie li fih l-qawa'id (Ontology) dial l'fraise.

| Ligne | Code | Explication (Darija/Français) |
| :--- | :--- | :--- |
| **1-8** | `@prefix ...` | Had les lignes kikhtasrou l-URLs t-twila. Bhal ila galti "men hna l'foug, finma nkteb `epcis:`, rahi kta'ni dik l-URL kamla". |
| **10** | `<http://.../strawberry>` | Hada hwa l'identité (URI) dial l'ontologie dialk. Kolla ontologie f'l'alam khass t-koun 'andha smiya wahda. |
| **11** | `rdf:type owl:Ontology` | Kant-goulo l-computer : "Hada rah fichie dial l'Ontologie machi ghir texte 'adi". |
| **12-13** | `rdfs:comment/label` | Ghir des notes pour l'humain bash na'rfou shnou hadshi. |
| **20** | `:StrawberryBatch` | Hna derna l-creátion dial l-Class "Batch dial l'fraise". |
| **21** | `rdfs:subClassOf epcis:ObjectEvent` | **Important !** Kant-goulo bli "Batch" hwa "Event" f-standard GS1. Bash l-projet dialk y-koun conforme m'a d-dawli (International). |
| **25** | `:MoroccanFarm` | Creátion dial Class "Ferme au Maroc". |
| **26** | `rdfs:subClassOf schema:Farm` | Kant-b'ou l'standard `schema.org` (li kist'mlo Google). |
| **30** | `:StrawberryVariety` | Class dial l-asnaf (variétés) dial l'fraise. |
| **40** | `:harvestDate` | Hna n-creyiw "DataProperty" (Khasiya dial l-ma'loumat). |
| **41** | `rdfs:domain :StrawberryBatch` | Kank-hibou bli dik l-date khassa b'StrawberryBatch. |
| **42** | `rdfs:range xsd:dateTime` | Kant-goulo l-format dialha khass y-koun Date o L-weqt. |
| **50** | `:brixValue` | Had l-khasiya smitha "Brix" (Taux de sucre). |
| **52** | `rdfs:range xsd:float` | Khass t-koun raqm (Décimal). |
| **60** | `:producedBy` | Hadi "ObjectProperty". Kat-rbet bin juj dial les classes (Fraise o Ferme). |
| **62** | `rdfs:range :MoroccanFarm` | Kat-goul bli l-fraise khass t-kon jaya men Ferme m'arifa f'l'ontologie. |
