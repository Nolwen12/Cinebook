from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class CinemaCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    adresse: Optional[str] = Field(default=None, max_length=255)


class CinemaUpdate(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=1, max_length=100)
    adresse: Optional[str] = Field(default=None, max_length=255)


class CinemaResponse(CinemaCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int