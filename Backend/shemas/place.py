from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class PlaceCreate(BaseModel):
    numero: str = Field(min_length=1, max_length=10)
    id_salle: int = Field(gt=0)


class PlaceUpdate(BaseModel):
    numero: Optional[str] = Field(default=None, min_length=1, max_length=10)
    id_salle: Optional[int] = Field(default=None, gt=0)


class PlaceResponse(PlaceCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int