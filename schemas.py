from pydantic import BaseModel
from datetime import datetime

class PortBase(BaseModel):
    ip: str
    port: int
    service: str | None = None
    banner: str | None = None

class PortCreate(PortBase):
    pass

class PortResponse(PortBase):
    id: int
    first_seen: datetime

    class Config:
        from_attributes = True