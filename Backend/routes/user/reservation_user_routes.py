from fastapi import APIRouter, Depends, HTTPException
from pymysql.err import IntegrityError
from Backend.services.authentification_services import get_current_user
from Backend.services.user import reservation_user_services as serv
from Backend.shemas.reservation import ReservationCreate, ReservationDetail

# Toutes ces routes exigent d'être connecté : l'id du client vient du token
router = APIRouter(prefix="/reservations", tags=["Réservations"])


@router.post("", status_code=201)
def post_hold(data: ReservationCreate, user: dict = Depends(get_current_user)):
    try:
        new_id = serv.hold_place(user["id"], data.id_place, data.id_seance)
    except IntegrityError as exc:
        if exc.args[0] != 1062:
            raise
        raise HTTPException(409, "Place déjà prise") from exc
    if new_id is None:
        raise HTTPException(404, "Place ou séance introuvable")
    return {"id": new_id}


@router.get("/me", response_model=list[ReservationDetail])
def read_my_reservations(user: dict = Depends(get_current_user)):
    return serv.read_reservations_client(user["id"])


@router.patch("/{reservation_id}/confirmer")
def confirm_reservation(reservation_id: int, user: dict = Depends(get_current_user)):
    confirme = serv.confirmer_reservation(reservation_id, user["id"])
    if not confirme:
        raise HTTPException(404, "Réservation introuvable, déjà confirmée ou expirée")
    return {"message": "Réservation confirmée"}


@router.delete("/{reservation_id}")
def cancel_reservation(reservation_id: int, user: dict = Depends(get_current_user)):
    annule = serv.annuler_reservation(reservation_id, user["id"])
    if not annule:
        raise HTTPException(404, "Réservation introuvable")
    return {"message": "Réservation annulée"}