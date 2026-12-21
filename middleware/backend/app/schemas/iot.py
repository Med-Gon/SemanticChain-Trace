from pydantic import BaseModel

class IoTData(BaseModel):
    batch_id: str
    temperature: float
    humidity: float
    device_id: str
