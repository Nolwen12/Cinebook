from fastapi import APIRouter, HTTPException, Depends
from services.admin import reservation_admin_services as serv
from services.user import reservation_user_services as user_serv
from shemas.reservation import ReservationResponse
from services.authentification_services import require_admin

# Protection admin à ajouter plus tard : dependencies=[Depends(require_admin)]
router = APIRouter(prefix="/admin/reservations", tags=["Réservations (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[ReservationResponse])
def read_all_reservation():
    return serv.read_all_reservation()


@router.get("/{reservation_id}", response_model=ReservationResponse)
def read_one_reservation(reservation_id: int):
    reservation = serv.read_one_reservation(reservation_id)
    if reservation is None:
        raise HTTPException(404, "Réservation inconnue")
    return reservation


@router.delete("/{reservation_id}")
def delete_reservation(reservation_id: int):
    supprime = serv.delete_reservation(reservation_id)
    if not supprime:
        raise HTTPException(404, "Réservation inconnue")
    return {"message": "Réservation annulée"}


# Optionnelle : utile pour la démonstration du hold temporaire
@router.post("/liberer-expires")
def liberer_holds_expires():
    nb = user_serv.liberer_holds_expires()
    return {"message": "Holds expirés libérés", "nombre": nb}