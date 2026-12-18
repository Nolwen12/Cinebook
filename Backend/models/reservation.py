from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Reservation:
    id: int
    id_client: int
    id_place: int
    id_seance: int
    statut: str
    date_creation: Optional[datetime] = None
    date_expiration: Optional[datetime] = None