from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional

class SeanceCreate(BaseModel):
    date_heure: datetime
    prix: Decimal = Field(ge=0, max_digits=8, decimal_places=2)
    id_film: int = Field(gt=0)
    id_salle: int = Field(gt=0)


class SeanceUpdate(BaseModel):
    date_heure: Optional[datetime] = None
    prix: Optional[Decimal] = Field(
        default=None,
        ge=0,
        max_digits=8,
        decimal_places=2
    )
    id_film: Optional[int] = Field(default=None, gt=0)
    id_salle: Optional[int] = Field(default=None, gt=0)


class SeanceResponse(SeanceCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class SeanceCatalogue(SeanceResponse):
    id_cinema: int
    salle_nom: str