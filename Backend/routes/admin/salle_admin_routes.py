from fastapi import APIRouter, HTTPException, Depends
from mysql.connector import IntegrityError
from services.admin import cinema_admin_services as serv
from shemas.cinema import CinemaCreate, CinemaUpdate, CinemaResponse
from services.authentification_services import require_admin

# Protection admin à ajouter plus tard : dependencies=[Depends(require_admin)]
router = APIRouter(prefix="/admin/cinemas", tags=["Cinémas (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[CinemaResponse])
def read_all_cinema():
    return serv.read_all_cinema()


@router.get("/{cinema_id}", response_model=CinemaResponse)
def read_one_cinema(cinema_id: int):
    cinema = serv.read_cinema(cinema_id)
    if cinema is None:
        raise HTTPException(404, "Cinéma inconnu")
    return cinema


@router.post("", status_code=201)
def create_cinema(cinema: CinemaCreate):
    new_id = serv.create_cinema(cinema)
    return {"id": new_id}


@router.patch("/{cinema_id}")
def update_cinema(cinema_id: int, cinema: CinemaUpdate):
    modifie = serv.update_cinema(cinema_id, cinema)
    if not modifie:
        raise HTTPException(404, "Cinéma inconnu")
    return {"message": "Cinéma modifié"}


@router.delete("/{cinema_id}")
def delete_cinema(cinema_id: int):
    try:
        supprime = serv.delete_cinema(cinema_id)
    except IntegrityError:
        raise HTTPException(409, "Cinéma encore utilisé par des salles")
    if not supprime:
        raise HTTPException(404, "Cinéma inconnu")
    return {"message": "Cinéma supprimé"}