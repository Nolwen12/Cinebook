from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, Literal

class ReservationCreate(BaseModel):
    id_place: int = Field(gt=0)
    id_seance: int = Field(gt=0)


class ReservationUpdate(BaseModel):
    statut: Literal["hold", "confirmed"]


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_client: int
    id_place: int
    id_seance: int
    statut: Literal["hold", "confirmed"]
    date_creation: Optional[datetime] = None
    date_expiration: Optional[datetime] = None