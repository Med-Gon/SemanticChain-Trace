# Rapport de Synthèse Scientifique — Conformité SoftwareX
======================================================

Ce document décrit les corrections appliquées à la plateforme **SemanticChain-Trace** à la suite de la révision académique, assurant la parfaite adéquation entre le manuscrit scientifique soumis et le dépôt logiciel associé.

---

## 1. Synthèse des Améliorations Apportées

Le tableau ci-dessous synthétise la correspondance entre les observations du réviseur et les modifications exécutées dans la base de code du projet :

| Observation du Professeur | Section Impactée | Action Corrective Réalisée | Statut Technologique |
|---|---|---|---|
| Incohérence dépôt/manuscrit | Structure Globale | Réorganisation sémantique du dépôt. Ajout de fichiers indispensables (`.gitignore`, `LICENSE` MIT, `.env.example`). | ✅ Résolu |
| Conteneurisation Docker absente | Infrastructure | Création de configurations Docker multi-stage (`backend/Dockerfile`, `frontend/Dockerfile`, et `docker-compose.yml`) avec réseau isolé. | ✅ Résolu |
| Mock silencieux - Détecteur YOLOv8 | Intelligence Artificielle | Suppression du score codé en dur (`85.0`/`92.5`). Intégration de l'inférence YOLOv8 et du calcul par chrominance d'analyse colorimétrique HSV de secours. | ✅ Résolu |
| Absence de scripts d'entraînement | Machine Learning | Ajout du script d'entraînement reproductible `scripts/train_yolov8.py`. Prise de précautions face au *data leakage* en séparant les données avant toute augmentation de données. | ✅ Résolu |
| Logic de simulation non documentée | Transparence | Ajout d'options de configuration explicites (`ALLOW_BLOCKCHAIN_MOCK`, `ALLOW_KAFKA_MOCK`), logs d'avertissements et restructuration des fallbacks. | ✅ Résolu |
| Modèle de score de confiance mathématiquement faible | Théorie | Refactoring vers un modèle de **Score de Confiance Composite Configurable**. Implémentation du principe de **non-compensation (Zero-Trust)**. | ✅ Résolu |
| Moteur de raisonnement sémantique trop limité | Web Sémantique | Enrichissement de `reasoner.py` avec **5 familles de règles OWL 2 RL** (transitivité, sous-classes, domaines, co-domaines, classes équivalentes, inverses). | ✅ Résolu |
| Suite de tests non fournie | Ingénierie Logicielle | Création de 13 tests unitaires et d'intégration avec `pytest` sous `backend/tests/` (couverture du moteur, de l'API et de la vision). | ✅ Résolu |
| Absence de chaîne CI/CD | Automatisation | Implémentation du pipeline GitHub Actions `.github/workflows/ci.yml`. | ✅ Résolu |
| Résultats scientifiques non reproductibles | Reproductibilité | Création du script d'évaluation de charge de performance sémantique `scripts/benchmark.py` et génération automatique du rapport de performance sémantique. | ✅ Résolu |

---

## 2. Validation Scientifique des Composants Majeurs

### A. Le Score de Confiance Composite Configurable
Pour répondre à l'objection selon laquelle un simple score pondéré n'est pas une "preuve cryptographique", nous l'avons renommé et configuré :
- **Formulation** :
  $$\text{Score} = \frac{\sum w_i \cdot C_i}{\sum w_i}$$
- **Non-compensation sémantique** : L'algorithme rejette la compensation. Dès qu'un seuil critique est rencontré (Ex. score de qualité d'image $< 30\%$ ou contradiction d'identité du lot dans le Knowledge Graph), le score global chute à $0.0$.
- **Absence de capteurs** : Les poids sont ré-alloués et redistribués dynamiquement si un service s'avère manquant.

### B. Moteur d'Inférence sémantique OWL 2 RL
Le module d'inférence réalise le calcul de clôture transitive et d'héritage sémantique en forward-chaining. À chaque événement sémantique de récolte, le graphe est saturé pour déduire automatiquement :
1. La position physique des conteneurs via la propriété transitive `core:locatedAt`.
2. Les relations de typage du produit (e.g. `domain:MoroccanStrawberry` $\rightarrow$ `core:Product`).
3. Les propriétés de liens inverses (`core:involves` $\leftrightarrow$ `core:involvedIn`).

---

## 3. Instructions d'Exécution et Reproduction

### 1. Lancement de la Suite de Tests Actuelle
Pour exécuter les 13 tests unitaires et valider les fonctionnalités de calcul, de vision, d'inférence sémantique et de routage API :
```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

### 2. Lancement du Benchmark de Scalabilité
Pour reproduire le comportement de traitement et valider la scalabilité linéaire du graphe de connaissances :
```bash
python scripts/benchmark.py
```
Les indicateurs de latence moyenne (mapping RDF, calcul de score de confiance composite, et ecrecover Web3) seront générés à l'adresse `docs/benchmark_report.md`.

### 3. Déploiement Complet via Docker
Pour lancer l'ensemble des services (FastAPI, React, Ganache Blockchain, MySQL, Apache Kafka) :
```bash
cp .env.example .env
docker-compose up --build
```
Les ontologies seront chargées automatiquement depuis le volume partagé hôte-conteneur.
