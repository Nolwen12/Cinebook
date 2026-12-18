from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, Literal

class ReservationCreate(BaseModel):
    id_place: int = Field(gt=0)
    id_seance: int = Field(gt=0)


# class ReservationUpdate(BaseModel):
#     statut: Literal["hold", "confirmed"]


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_client: int
    id_place: int
    id_seance: int
    statut: Literal["hold", "confirmed"]
    date_creation: Optional[datetime] = None
    date_expiration: Optional[datetime] = None

class PlaceStatut(BaseModel):
    id: int
    numero: str
    statut: Literal["libre", "hold", "confirmed"]

from decimal import Decimal


class ReservationDetail(BaseModel):
    id: int
    statut: Literal["hold", "confirmed"]
    date_expiration: Optional[datetime] = None
    place: str
    salle_nom: str
    date_heure: datetime
    prix: Decimal  # même type que dans shemas/seance.py
    film: str