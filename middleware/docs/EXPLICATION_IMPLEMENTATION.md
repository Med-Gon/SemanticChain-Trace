# 🍓 Walkthrough d'Implémentation : Phase 1 - Semantic Bridge Foundation

Ce document explique en détail chaque fichier créé pour le projet **SemanticChain-Trace** (Cas d'usage : Fraises Marocaines).

---

## 1. `ontologies/strawberry.ttl` (Le Cerveau)
C'est ici qu'on définit le **langage sémantique** du projet.

- **Lignes 1-8 (@prefix)** : On définit des raccourcis. Par exemple, au lieu d'écrire l'URL complète de GS1, on écrit juste `epcis:`.
- **Lignes 10-14 (Ontology Declaration)** : Métadonnées sur le fichier (titre, commentaire).
- **Lignes 20-22 (StrawberryBatch)** : On crée une "Classe" pour les lots de fraises. Elle hérite d'EPCIS, le standard mondial de traçabilité.
- **Lignes 25-27 (MoroccanFarm)** : Classe pour les fermes au Maroc (ex: Larache).
- **Lignes 40-42 (harvestDate)** : Une propriété pour dire "Chaque lot a une date de récolte".
- **Lignes 50-52 (brixValue)** : Propriété pour le taux de sucre (Brix) - très important pour la qualité de la fraise.

---

## 2. `backend/requirements.txt` (Les Outils)
Liste des bibliothèques Python nécessaires :
- **fastapi & uvicorn** : Pour créer le serveur web.
- **rdflib** : La bibliothèque magique pour manipuler les graphes RDF (Triples).
- **pydantic** : Pour valider que les données envoyées à l'API sont correctes.

---

## 3. `backend/app/bridge/mapper.py` (Le Traducteur)
C'est le code qui transforme une donnée simple en Knowledge Graph.

- **Lignes 9-14 (Namespace)** : On dit au code Python quelles ontologies utiliser (dont celle qu'on a créée).
- **Ligne 17 (__init__)** : On initialise un graphe vide.
- **Ligne 22 (map_harvest_event)** : La fonction principale. Elle prend un dictionnaire Python (data) en entrée.
- **Lignes 33-37 (Triple Creation)** : C'est ici que la magie opère. On crée des "Triplets" (Sujet -> Prédicat -> Objet). 
  *Exemple : `Batch_001` -> `est de variété` -> `Sabrina`.*
- **Ligne 46 (serialize)** : On transforme le graphe en texte format "Turtle" (celui qu'on peut lire).

---

## 4. `backend/app/schemas/trace.py` (Le Filtre)
- Utilise **Pydantic** pour définir à quoi doit ressembler l'objet envoyé par l'utilisateur. 
- Si un utilisateur oublie d'envoyer le `brix` ou le `batch_id`, l'API renverra une erreur automatiquement (Sécurité).

---

## 5. `backend/app/api/v1/trace.py` (La Route)
- **Ligne 11 (@router.post)** : On crée l'URL `/api/v1/trace/harvest`. C'est l'entrée du système.
- **Ligne 17 (rdf_data = mapper...)** : On appelle notre "Traducteur" pour convertir les données reçues.
- **Ligne 21 (Result)** : On renvoie le résultat au format RDF à l'utilisateur pour confirmer que le mapping a réussi.

---

## 6. `backend/app/api/main.py` (Le Chef d'Orchestre)
- C'est le point d'entrée de toute l'application.
- Il regroupe toutes les routes (V1) et démarre le serveur FastAPI.

---

### 📝 Résumé du flux :
1. Le fermier envoie un JSON (Data) à l'API.
2. L'API vérifie grâce au **Schema**.
3. Le **Mapper** transforme le JSON en RDF grâce à l'**Ontologie**.
4. Le système est prêt à stocker ce RDF dans un **Knowledge Graph**.
