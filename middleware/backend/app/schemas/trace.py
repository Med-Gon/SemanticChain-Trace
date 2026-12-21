from pydantic import BaseModel
from typing import Optional

class HarvestEvent(BaseModel):
    batch_id: str
    farm_name: str
    region: str
    variety: str
    brix: float
    notes: Optional[str] = None
    image: Optional[str] = None # Base64 string
