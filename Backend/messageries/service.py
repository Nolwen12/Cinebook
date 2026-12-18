from uuid import uuid4
from sqlmodel import Session, select
from Backend.messageries.models import Message, MessageCreate, Sender


def creer_conversation(session: Session, id_utilisateur: int, data: MessageCreate):
    return _enregistrer_message(session, id_utilisateur, str(uuid4()), Sender.user, data)


def repondre(
    session: Session, conversation_id: str, id_utilisateur: int, sender: Sender, data: MessageCreate
) -> Message:
    proprietaire = session.exec(
        select(Message.id_utilisateur).where(Message.conversation_id == conversation_id).limit(1)
    ).first()

    if proprietaire is None:
        raise ValueError("Conversation introuvable")
    if sender != Sender.admin and (sender != Sender.user or proprietaire != id_utilisateur):
        raise PermissionError("Accès refusé")

    return _enregistrer_message(session, proprietaire, conversation_id, sender, data)


def _enregistrer_message(
    session: Session, id_utilisateur: int, conversation_id: str, sender: Sender, data: MessageCreate
) -> Message:
    content = data.content.strip()
    if not content:
        raise ValueError("Le message ne peut pas être vide")

    message = Message(
        id_utilisateur=id_utilisateur,
        conversation_id=conversation_id,
        sender=sender,
        content=content,
    )

    session.add(message)
    session.commit()
    session.refresh(message)

    return message


def lire_messages(
    session: Session,
    conversation_id: str,
    id_utilisateur: int,
    sender: Sender
) -> list[Message]:

    requete = select(Message).where(
        Message.conversation_id == conversation_id
    )

    if sender != Sender.admin:
        requete = requete.where(
            Message.id_utilisateur == id_utilisateur
        )

    requete = requete.order_by(
        Message.created_at,
        Message.id_message
    )

    messages = session.exec(requete).all()

    if not messages:
        raise ValueError("Conversation introuvable")

    return list(messages)


def lister_conversations(
    session: Session,
    id_utilisateur: int,
    sender: Sender
) -> list[str]:

    requete = select(Message.conversation_id).distinct()

    if sender != Sender.admin:
        requete = requete.where(
            Message.id_utilisateur == id_utilisateur
        )

    conversations = session.exec(requete).all()

    return list(conversations)