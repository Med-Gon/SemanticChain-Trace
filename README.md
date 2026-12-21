# SemanticChain-Trace

Middleware that sits beside an existing ledger and turns each agri-food supply-chain
event into three linked artefacts:

1. an RDF description aligned with GS1 EPCIS 2.0 and PROV-O, validated with SHACL;
2. a digest anchored on the ledger (in-process hash chain or an EVM node);
3. a W3C Verifiable Credential 2.0 secured with a Data Integrity proof
   (`eddsa-jcs-2022`, Ed25519, `did:key` issuer) that anyone can verify with standard
   libraries.

Each credential carries a non-compensatory trust score built from four checks:
ledger anchoring, SHACL conformance, image-based quality evidence from a fine-tuned
YOLOv8 detector, and SPARQL coherence queries. A component that falls at or below its
veto threshold sets the score to 0, whatever the other components say.

This repository contains the middleware and everything needed to reproduce the
experiments of the accompanying article (under review).

## Repository layout

```
middleware/            FastAPI backend, React dashboard, ontologies, Solidity contract
  backend/app/bridge/  pipeline_v2.py (Semantic Bridge), mapper_v2.py, trust_engine.py, reasoner.py
  backend/app/core/    signing.py (eddsa-jcs-2022), ledger.py (hash chain / EVM)
  backend/tests/       unit tests (pytest)
  ontologies/          Turtle ontologies and SHACL shapes
  contracts/           Traceability.sol
experiments/
  scripts/             01 to 07: dataset conversion, training, credential interoperability,
                       latency, trust evaluation, reasoner scaling, sample credential
  interop/             independent Node.js verifier (Digital Bazaar libraries)
  results/             raw outputs behind every table of the article (JSON/CSV)
  training/            YOLOv8 training arguments, curves and per-epoch metrics (3 seeds x 2 sizes)
```

## Pipeline order

For each event the Semantic Bridge runs, in this order: YOLOv8 quality audit of the
optional lot image, EPCIS/PROV-O mapping, SHACL validation, SPARQL coherence checks,
anchoring of the event digest, trust score, credential signing, anchoring of the
credential digest, then merge into the knowledge graph with an OWL 2 RL rule subset
(applied after every insertion or every N insertions).

Default trust weights: ledger 0.25, SHACL 0.20, AI 0.40, coherence 0.15.
Veto thresholds: 0, 0.4, 0.3 and 0. Labels: trusted at 0.8 or above, review from 0.5,
rejected below 0.5. All are configurable.

## Running the middleware

Python 3.11 and Node.js 20 or later.

```bash
cd middleware/backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# Fine-tuned detector: download best.pt from the release assets into backend/models/
export DATABASE_URL=sqlite:///./sct.db                # or a MySQL URL, see .env.example
python -c "from app.core.init_db import init_db; init_db()"   # seeds admin@trace.com / admin123
uvicorn app.api.main:app --port 8000
```

```bash
cd middleware/frontend
npm install --legacy-peer-deps
npx vite --port 3000
```

Optional environment variables: `SCT_MODEL_PATH` (detector weights),
`SCT_ISSUER_SEED` (hex seed of the Ed25519 issuer key), `SCT_LEDGER_RPC` and
`SCT_CONTRACT` (anchor on an EVM node instead of the in-process hash chain).
`docker-compose.yml` starts the backend, the dashboard and MySQL.

Tests: `cd middleware/backend && pytest tests`.

## Reproducing the experiments

Install the middleware requirements plus PyTorch for your GPU, then from `experiments/`:

| Step | Command | Output |
|---|---|---|
| Dataset | `python scripts/01_convert_dataset.py <raw_dir> data/yolo` | YOLO-format dataset, official split |
| Detector | `python scripts/02_train_yolo.py data/yolo/dataset.yaml .` | `runs/`, `results/yolo_runs.csv`, `results/yolo_summary.json` |
| Credentials | `python scripts/03_vc_interop_cases.py results/vc_cases.json` then `cd interop && npm install && node verify.mjs ../results/vc_cases.json` | `results/vc_*.json` |
| Latency | `bash scripts/run_latency_all.sh` (Docker needed for Ganache 7.9.2) | `results/latency_*.json/csv` |
| Trust | `python scripts/05_trust_eval.py` | `results/trust_eval.json`, `results/trust_events.csv` |
| Reasoner | `python scripts/06_reasoner_scaling.py` | `results/microbench.json` |
| Sample credential | `python scripts/07_sample_credential.py <image> results/sample_credential.json` | one signed credential |

The reported runs used an Intel Core i7-14700K, 32 GB RAM, an NVIDIA RTX 4070 and
Windows 11. Timings will differ on other machines; the relative costs should not.

## Dataset

Strawberry disease dataset of Afzaal et al., "An Instance Segmentation Model for
Strawberry Diseases Based on Mask R-CNN", *Sensors* 21(19):6565, 2021
(https://doi.org/10.3390/s21196565), CC BY 4.0. We used the Supervisely release from
https://datasetninja.com/strawberry-disease-detection with its official
train/validation/test split. The dataset is not redistributed here.

## Origin

This code is a revision of the original SemanticChain-Trace prototype
(https://github.com/Yasser-01010-IT/SEMANTICCHAIN-TRACE). The revision adds the
EPCIS/PROV-O mapper with SHACL validation, real Ed25519 signing with `eddsa-jcs-2022`,
the abstract ledger interface, the instrumented pipeline with corrected stage order
(the original computed the trust score before anchoring), the fine-tuned detector and
the experiment scripts.

## Licence

MIT, see `LICENSE`.
