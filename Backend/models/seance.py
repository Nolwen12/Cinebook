from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

@dataclass
class Seance:
    id: int
    date_heure: datetime
    prix: Decimal
    id_film: int
    id_salle: int