from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlmodel import Session

from Backend.messageries.database import get_session, settings
from Backend.messageries.models import MessageCreate, MessageRead, Sender
from Backend.messageries.auth import CurrentUser, get_current_user, get_demo_user
from Backend.messageries import service
from Backend.messageries.send import envoyer_notification


utilisateur = get_demo_user if settings.messagerie_demo else get_current_user

router = APIRouter(
    prefix="/conversations",
    tags=["Messagerie"]
)



@router.post("", response_model=MessageRead, status_code=201)
def creer_conversation(
    data: MessageCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: CurrentUser = Depends(utilisateur)
):
    if user.role != Sender.user:
        raise HTTPException(
            status_code=403,
            detail="Seul un utilisateur peut créer une conversation"
        )

    try:
        message = service.creer_conversation(
            session,
            user.id_utilisateur,
            data
        )
    except ValueError as erreur:
        raise HTTPException(status_code=400, detail=str(erreur)) from erreur

    background_tasks.add_task(envoyer_notification, message)
    return message


@router.get("", response_model=list[str])
def lister_conversations(
    session: Session = Depends(get_session),
    user: CurrentUser = Depends(utilisateur)
):
    return service.lister_conversations(
        session,
        user.id_utilisateur,
        user.role
    )


# Lire le message dans conversation
@router.get("/{conversation_id}/messages", response_model=list[MessageRead])
def lire_messages(
    conversation_id: str,
    session: Session = Depends(get_session),
    user: CurrentUser = Depends(utilisateur)
):
    try:
        return service.lire_messages(
            session,
            conversation_id,
            user.id_utilisateur,
            user.role
        )
    except ValueError as erreur:
        raise HTTPException(status_code=404, detail=str(erreur)) from erreur


#  Répondre à une conversation
@router.post("/{conversation_id}/messages", response_model=MessageRead, status_code=201)
def repondre(
    conversation_id: str,
    data: MessageCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: CurrentUser = Depends(utilisateur)
):
    try:
        message = service.repondre(
            session,
            conversation_id,
            user.id_utilisateur,
            user.role,
            data
        )
    except PermissionError as erreur:
        raise HTTPException(status_code=403, detail=str(erreur)) from erreur
    except ValueError as erreur:
        raise HTTPException(status_code=400, detail=str(erreur)) from erreur

    background_tasks.add_task(envoyer_notification, message)
    return message