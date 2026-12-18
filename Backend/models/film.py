from dataclasses import dataclass
from typing import Optional

@dataclass
class Film:
    id: int
    titre: str
    duree: int
    description: Optional[str] = None