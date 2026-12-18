from dataclasses import dataclass

@dataclass
class Client:
    id: int
    nom: str
    email: str
    password_hash: str
    role: str = "user"