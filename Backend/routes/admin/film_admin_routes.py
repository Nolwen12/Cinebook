from fastapi import APIRouter, HTTPException, Depends
from pymysql.err import IntegrityError
from Backend.services.admin import film_admin_services as serv
from Backend.shemas.film import FilmCreate, FilmUpdate, FilmResponse
from Backend.services.authentification_services import require_admin

router = APIRouter(prefix="/admin/films", tags=["Films (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[FilmResponse])
def read_all_film():
    return serv.read_all_film()


@router.get("/{film_id}", response_model=FilmResponse)
def read_one_film(film_id: int):
    film = serv.read_one_film(film_id)
    if film is None:
        raise HTTPException(404, "Film inconnu")
    return film


@router.post("", status_code=201)
def create_film(film: FilmCreate):
    new_id = serv.create_film(film)
    return {"id": new_id}


@router.patch("/{film_id}")
def update_film(film_id: int, film: FilmUpdate):
    modifie = serv.update_film(film_id, film)
    if not modifie:
        raise HTTPException(404, "Film inconnu")
    return {"message": "Film modifié"}


@router.delete("/{film_id}")
def delete_film(film_id: int):
    try:
        supprime = serv.delete_film(film_id)
    except IntegrityError:
        raise HTTPException(409, "Film encore utilisé par des séances")
    if not supprime:
        raise HTTPException(404, "Film inconnu")
    return {"message": "Film supprimé"}