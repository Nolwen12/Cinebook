from fastapi import APIRouter, HTTPException, Depends
from mysql.connector import IntegrityError
from services.admin import client_admin_services as serv
from shemas.client import ClientUpdate, ClientResponse
from services.authentification_services import require_admin

# Protection admin à ajouter plus tard : dependencies=[Depends(require_admin)]
router = APIRouter(prefix="/admin/clients", tags=["Clients (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[ClientResponse])
def read_all_client():
    return serv.read_all_client()


@router.get("/{client_id}", response_model=ClientResponse)
def read_one_client(client_id: int):
    client = serv.read_one_client(client_id)
    if client is None:
        raise HTTPException(404, "Client inconnu")
    return client


@router.patch("/{client_id}")
def update_client(client_id: int, client: ClientUpdate):
    try:
        modifie = serv.update_client(client_id, client)
    except IntegrityError:
        raise HTTPException(409, "Email déjà utilisé")
    if not modifie:
        raise HTTPException(404, "Client inconnu")
    return {"message": "Client modifié"}


@router.delete("/{client_id}")
def delete_client(client_id: int):
    try:
        supprime = serv.delete_client(client_id)
    except IntegrityError:
        raise HTTPException(409, "Client encore lié à des réservations")
    if not supprime:
        raise HTTPException(404, "Client inconnu")
    return {"message": "Client supprimé"}


# TODO : route de création (POST), à écrire quand le service d'authentification
# sera prêt : elle doit hasher le mot de passe de ClientCreate avant d'appeler
# serv.create_client, et intercepter IntegrityError (email déjà utilisé -> 409).