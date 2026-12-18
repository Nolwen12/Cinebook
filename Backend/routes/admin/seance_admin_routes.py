from fastapi import APIRouter, HTTPException, Depends
from mysql.connector import IntegrityError
from services.admin import seance_admin_services as serv
from shemas.seance import SeanceCreate, SeanceUpdate, SeanceResponse
from services.authentification_services import require_admin

# Protection admin à ajouter plus tard : dependencies=[Depends(require_admin)]
router = APIRouter(prefix="/admin/seances", tags=["Séances (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[SeanceResponse])
def read_all_seance():
    return serv.read_all_seance()


@router.get("/{seance_id}", response_model=SeanceResponse)
def read_one_seance(seance_id: int):
    seance = serv.read_seance(seance_id)
    if seance is None:
        raise HTTPException(404, "Séance inconnue")
    return seance


@router.post("", status_code=201)
def create_seance(seance: SeanceCreate):
    try:
        new_id = serv.create_seance(seance)
    except IntegrityError:
        raise HTTPException(409, "Film ou salle inexistant")
    return {"id": new_id}


@router.patch("/{seance_id}")
def update_seance(seance_id: int, seance: SeanceUpdate):
    try:
        modifie = serv.update_seance(seance_id, seance)
    except IntegrityError:
        raise HTTPException(409, "Film ou salle inexistant")
    if not modifie:
        raise HTTPException(404, "Séance inconnue")
    return {"message": "Séance modifiée"}


@router.delete("/{seance_id}")
def delete_seance(seance_id: int):
    try:
        supprime = serv.delete_seance(seance_id)
    except IntegrityError:
        raise HTTPException(409, "Séance encore utilisée par des réservations")
    if not supprime:
        raise HTTPException(404, "Séance inconnue")
    return {"message": "Séance supprimée"}