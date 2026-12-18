from typing import Literal

from pydantic import BaseModel
from fastapi import HTTPException
from fastapi.security import HTTPBearer
from Backend.messageries.models import Sender


bearer = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    id_utilisateur: int
    role: Sender


def get_current_user() -> CurrentUser:
    raise HTTPException(
        status_code=503,
        detail="Authentification en attente de configuration"
    )


def get_demo_user(profil: Literal["client1", "client2", "admin"] = "client1") -> CurrentUser:
    if profil == "admin":
        return CurrentUser(id_utilisateur=3, role=Sender.admin)
    return CurrentUser(id_utilisateur=1 if profil == "client1" else 2, role=Sender.user)