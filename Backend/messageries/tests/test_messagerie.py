import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from Backend.messageries import routes
from Backend.messageries.auth import CurrentUser, get_current_user
from Backend.messageries.database import get_session
from Backend.messageries.models import Message, MessageCreate, Sender
from Backend.messageries.service import creer_conversation, repondre


@pytest.fixture
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_echange_admin_et_proprietaire(session):
    conversation = creer_conversation(session, 12, MessageCreate(content="Bonjour")).conversation_id
    repondre(session, conversation, 3, Sender.admin, MessageCreate(content=" Bien reçu "))
    repondre(session, conversation, 12, Sender.user, MessageCreate(content="Merci"))

    messages = session.exec(select(Message).order_by(Message.id_message)).all()
    assert all(m.id_utilisateur == 12 and m.conversation_id == conversation for m in messages)
    assert [(m.sender, m.content) for m in messages] == [
        (Sender.user, "Bonjour"), (Sender.admin, "Bien reçu"), (Sender.user, "Merci")
    ]


def test_reponses_refusees_sans_enregistrement(session):
    data = MessageCreate(content="Bonjour")
    conversation = creer_conversation(session, 12, data).conversation_id
    with pytest.raises(PermissionError):
        repondre(session, conversation, 99, Sender.user, data)
    with pytest.raises(ValueError, match="introuvable"):
        repondre(session, "inconnue", 3, Sender.admin, data)
    with pytest.raises(ValueError, match="vide"):
        repondre(session, conversation, 12, Sender.user, MessageCreate(content="  "))
    assert len(session.exec(select(Message)).all()) == 1


def test_notifications_uniquement_apres_enregistrement(session, monkeypatch):
    app = FastAPI()
    app.include_router(routes.router)
    app.dependency_overrides[get_session] = lambda: session
    user = CurrentUser(id_utilisateur=12, role=Sender.user)
    app.dependency_overrides[get_current_user] = lambda: user
    notifications = []

    def enregistrer_notification(message):
        notifications.append((message.id_message, message.id_utilisateur, message.sender))

    monkeypatch.setattr(routes, "envoyer_notification", enregistrer_notification)
    with TestClient(app) as client:
        creation = client.post("/conversations", json={"content": "Bonjour"})
        assert creation.status_code == 201
        url = f"/conversations/{creation.json()['conversation_id']}/messages"
        assert client.get(url).status_code == 200
        user = CurrentUser(id_utilisateur=99, role=Sender.user)
        assert client.post(url, json={"content": "Test"}).status_code == 403
        user = CurrentUser(id_utilisateur=3, role=Sender.admin)
        reponse = client.post(url, json={"content": "Bien reçu"})
        assert reponse.status_code == 201

    assert notifications == [
        (creation.json()["id_message"], 12, Sender.user),
        (reponse.json()["id_message"], 12, Sender.admin),
    ]


def test_jwt_commun_au_compte_et_aux_conversations(session, monkeypatch):
    from Backend.main import app as application
    from Backend.services import authentification_services as auth

    client_data = {"id": 12, "nom": "Client", "email": "client@example.org", "role": "user"}
    monkeypatch.setattr(auth, "authenticate_client", lambda email, password: client_data)
    monkeypatch.setattr(routes, "envoyer_notification", lambda message: None)
    monkeypatch.setitem(application.dependency_overrides, get_session, lambda: session)
    client = TestClient(application)
    url = "/api/conversations"
    assert client.get(url + "?profil=admin").status_code == 401
    login = client.post("/api/auth/login", json={"email": client_data["email"], "password": "test"})
    token = login.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    assert client.get("/api/admin/salles").status_code == 403
    creation = client.post(url, json={"content": "Bonjour"})
    assert creation.status_code == 201
    discussion = f"{url}/{creation.json()['conversation_id']}/messages"
    admin = auth.create_token({"id": 3, "role": "admin"})
    reponse = client.post(discussion, headers={"Authorization": f"Bearer {admin}"}, json={"content": "OK"})
    assert reponse.status_code == 201
    assert reponse.json()["id_utilisateur"] == 12
    assert [m["sender"] for m in client.get(discussion).json()] == ["user", "admin"]