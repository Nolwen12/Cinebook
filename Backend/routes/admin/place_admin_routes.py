from fastapi import APIRouter, HTTPException, Depends
from mysql.connector import IntegrityError
from services.admin import place_admin_services as serv
from shemas.place import PlaceCreate, PlaceUpdate, PlaceResponse
from services.authentification_services import require_admin

# Protection admin à ajouter plus tard : dependencies=[Depends(require_admin)]
router = APIRouter(prefix="/admin/places", tags=["Places (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[PlaceResponse])
def read_all_place():
    return serv.read_all_place()


@router.get("/{place_id}", response_model=PlaceResponse)
def read_one_place(place_id: int):
    place = serv.read_place(place_id)
    if place is None:
        raise HTTPException(404, "Place inconnue")
    return place


@router.post("", status_code=201)
def create_place(place: PlaceCreate):
    try:
        new_id = serv.create_place(place)
    except IntegrityError:
        raise HTTPException(409, "Salle inexistante ou numéro déjà utilisé dans cette salle")
    return {"id": new_id}


@router.patch("/{place_id}")
def update_place(place_id: int, place: PlaceUpdate):
    try:
        modifie = serv.update_place(place_id, place)
    except IntegrityError:
        raise HTTPException(409, "Salle inexistante ou numéro déjà utilisé dans cette salle")
    if not modifie:
        raise HTTPException(404, "Place inconnue")
    return {"message": "Place modifiée"}


@router.delete("/{place_id}")
def delete_place(place_id: int):
    try:
        supprime = serv.delete_place(place_id)
    except IntegrityError:
        raise HTTPException(409, "Place encore utilisée par des réservations")
    if not supprime:
        raise HTTPException(404, "Place inconnue")
    return {"message": "Place supprimée"}