# Explication Ligne par Ligne : `backend/app/schemas/trace.py`

Hada hwa l-fichie li kiy-verify wash l-data li jaya men l'berrat m-qadda.

| Ligne | Code | Explication (Darija/Français) |
| :--- | :--- | :--- |
| **1** | `from pydantic import BaseModel` | Importation dial "BaseModel". Hada hwa l-asas bash n-creyiw des modèles de données f'FastAPI. |
| **2** | `from typing import Optional` | Kan-import-iw "Optional" bash n-goulo bli shi hwayej machi darouri y-kounou (Optionnels). |
| **4** | `class HarvestEvent(BaseModel):` | Hna derna l-creátion dial l-modèle "HarvestEvent". Hada hwa l-format li khass l-client y-sseft. |
| **5** | `batch_id: str` | L-identifiant dial l-batch khass y-koun texte (`str`). |
| **6** | `farm_name: str` | Smiya dial l-ferme (ex: "Coopérative Larache") khassha t-koun texte. |
| **7** | `region: str` | L-blasa (Region) khassha t-koun texte. |
| **8** | `variety: str` | L-asnaf dial l'fraise (ex: "Fortuna"). |
| **9** | `brix: float` | **Important** : L-Brix khass y-koun raqm (`float`) bach l'Mapper y-qder y-der bih khedmtou. |
| **10** | `notes: Optional[str] = None` | Had l-haja machi darouriya. Ila bgha l-flah y-zid shi note, y-zidha. |
