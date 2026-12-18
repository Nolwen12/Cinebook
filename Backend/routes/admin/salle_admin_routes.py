from fastapi import APIRouter, Depends, HTTPException
from pymysql.err import IntegrityError

from Backend.services.admin import salle_admin_services as serv
from Backend.services.authentification_services import require_admin
from Backend.shemas.salle import SalleCreate, SalleResponse, SalleUpdate

router = APIRouter(prefix="/admin/salles", tags=["Salles (admin)"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[SalleResponse])
def read_all_salle():
    return serv.read_all_salle()


@router.get("/{salle_id}", response_model=SalleResponse)
def read_one_salle(salle_id: int):
    salle = serv.read_salle(salle_id)
    if salle is None:
        raise HTTPException(404, "Salle inconnue")
    return salle


@router.post("", status_code=201)
def create_salle(salle: SalleCreate):
    try:
        return {"id": serv.create_salle(salle)}
    except IntegrityError as exc:
        raise HTTPException(409, "Cinéma inexistant") from exc


@router.patch("/{salle_id}")
def update_salle(salle_id: int, salle: SalleUpdate):
    try:
        if not serv.update_salle(salle_id, salle):
            raise HTTPException(404, "Salle inconnue")
    except IntegrityError as exc:
        raise HTTPException(409, "Cinéma inexistant") from exc
    return {"message": "Salle modifiée"}


@router.delete("/{salle_id}")
def delete_salle(salle_id: int):
    try:
        if not serv.delete_salle(salle_id):
            raise HTTPException(404, "Salle inconnue")
    except IntegrityError as exc:
        raise HTTPException(409, "Salle encore utilisée par des places ou des séances") from exc
    return {"message": "Salle supprimée"}
