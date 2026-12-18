from dataclasses import dataclass
from typing import Optional

@dataclass
class Cinema:
    id: int
    nom: str
    adresse: Optional[str] = None