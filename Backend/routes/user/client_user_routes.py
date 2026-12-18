from fastapi import APIRouter, Depends, HTTPException
from pymysql.err import IntegrityError
from Backend.services.authentification_services import get_current_user
from Backend.services.admin import client_admin_services as serv
from Backend.shemas.client import ClientUpdate, ClientResponse

# Compte de l'utilisateur connecté : l'id vient toujours du token, jamais de l'URL
router = APIRouter(prefix="/users/me", tags=["Compte"])


@router.get("", response_model=ClientResponse)
def read_my_account(user: dict = Depends(get_current_user)):
    client = serv.read_client(user["id"])
    if client is None:
        raise HTTPException(404, "Client inconnu")
    return client


@router.patch("")
def update_my_account(data: ClientUpdate, user: dict = Depends(get_current_user)):
    try:
        modifie = serv.update_client(user["id"], data)
    except IntegrityError:
        raise HTTPException(409, "Email déjà utilisé")
    if not modifie:
        raise HTTPException(404, "Client inconnu")
    return {"message": "Compte modifié"}


@router.delete("")
def delete_my_account(user: dict = Depends(get_current_user)):
    try:
        supprime = serv.delete_client(user["id"])
    except IntegrityError:
        raise HTTPException(409, "Compte lié à des réservations : annulez-les d'abord")
    if not supprime:
        raise HTTPException(404, "Client inconnu")
    return {"message": "Compte supprimé"}