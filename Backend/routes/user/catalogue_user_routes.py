from fastapi import APIRouter, HTTPException
from Backend.services.user import cinema_user_services as cinema_serv
from Backend.services.user import film_user_services as film_serv
from Backend.services.user import salle_user_services as salle_serv
from Backend.services.user import place_user_services as place_serv
from Backend.services.user import seance_user_services as seance_serv
from Backend.services.user import reservation_user_services as reservation_serv
from Backend.shemas.cinema import CinemaResponse
from Backend.shemas.film import FilmResponse
from Backend.shemas.salle import SalleResponse
from Backend.shemas.place import PlaceResponse
from Backend.shemas.seance import SeanceCatalogue
from Backend.shemas.reservation import PlaceStatut

# Catalogue en lecture seule, public pour l'instant.
# Si l'équipe décide qu'il faut être connecté : dependencies=[Depends(get_current_user)]
router = APIRouter(tags=["Catalogue"])


# ---------- Cinémas ----------
@router.get("/cinemas", response_model=list[CinemaResponse])
def read_all_cinema():
    return cinema_serv.read_all_cinema()


@router.get("/cinemas/{cinema_id}", response_model=CinemaResponse)
def read_one_cinema(cinema_id: int):
    cinema = cinema_serv.read_cinema(cinema_id)
    if cinema is None:
        raise HTTPException(404, "Cinéma inconnu")
    return cinema


# ---------- Films ----------
@router.get("/films", response_model=list[FilmResponse])
def read_all_film():
    return film_serv.read_all_film()


@router.get("/films/{film_id}", response_model=FilmResponse)
def read_one_film(film_id: int):
    film = film_serv.read_one_film(film_id)
    if film is None:
        raise HTTPException(404, "Film inconnu")
    return film


@router.get("/films/{film_id}/seances", response_model=list[SeanceCatalogue])
def read_seances_by_film(film_id: int):
    return seance_serv.read_seances_by_film(film_id)


# ---------- Salles ----------
@router.get("/salles", response_model=list[SalleResponse])
def read_all_salle():
    return salle_serv.read_all_salle()


@router.get("/salles/{salle_id}", response_model=SalleResponse)
def read_one_salle(salle_id: int):
    salle = salle_serv.read_salle(salle_id)
    if salle is None:
        raise HTTPException(404, "Salle inconnue")
    return salle


# ---------- Places ----------
@router.get("/places", response_model=list[PlaceResponse])
def read_all_place():
    return place_serv.read_all_place()


@router.get("/places/{place_id}", response_model=PlaceResponse)
def read_one_place(place_id: int):
    place = place_serv.read_place(place_id)
    if place is None:
        raise HTTPException(404, "Place inconnue")
    return place


# ---------- Séances ----------
@router.get("/seances", response_model=list[SeanceCatalogue])
def read_all_seance():
    return seance_serv.read_all_seance()


@router.get("/seances/{seance_id}", response_model=SeanceCatalogue)
def read_one_seance(seance_id: int):
    seance = seance_serv.read_seance(seance_id)
    if seance is None:
        raise HTTPException(404, "Séance inconnue")
    return seance


@router.get("/seances/{seance_id}/places", response_model=list[PlaceStatut])
def read_places_seance(seance_id: int):
    # Places de la salle de la séance avec leur statut : libre, hold ou confirmed
    places = reservation_serv.read_places_seance(seance_id)
    if not places:
        raise HTTPException(404, "Séance inconnue")
    return places