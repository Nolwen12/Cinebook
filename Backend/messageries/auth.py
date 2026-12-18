from typing import Literal

from pydantic import BaseModel
from fastapi import Depends
from Backend.messageries.models import Sender
from Backend.services.authentification_services import get_current_user as utilisateur_jwt


class CurrentUser(BaseModel):
    id_utilisateur: int
    role: Sender


def get_current_user(user: dict = Depends(utilisateur_jwt)) -> CurrentUser:
    return CurrentUser(id_utilisateur=user["id"], role=user["role"])


def get_demo_user(profil: Literal["client1", "client2", "admin"] = "client1") -> CurrentUser:
    if profil == "admin":
        return CurrentUser(id_utilisateur=3, role=Sender.admin)
    return CurrentUser(id_utilisateur=1 if profil == "client1" else 2, role=Sender.user)