from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class FilmCreate(BaseModel):
    titre: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    duree: int = Field(gt=0)


class FilmUpdate(BaseModel):
    titre: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    duree: Optional[int] = Field(default=None, gt=0)


class FilmResponse(FilmCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int