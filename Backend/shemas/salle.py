from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class SalleCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=50)
    id_cinema: int = Field(gt=0)


class SalleUpdate(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=1, max_length=50)
    id_cinema: Optional[int] = Field(default=None, gt=0)


class SalleResponse(SalleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    