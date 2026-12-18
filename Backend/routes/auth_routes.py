from fastapi import APIRouter, HTTPException
from mysql.connector import IntegrityError
from services import authentification_services as auth_serv
from shemas.client import ClientCreate, LoginRequest, TokenResponse  # LoginRequest et TokenResponse sont à ajouter

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", status_code=201)
def register(client: ClientCreate):
    try:
        new_id = auth_serv.register_client(client)
    except IntegrityError:
        raise HTTPException(409, "Email déjà utilisé")
    return {"id": new_id}


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest):
    client = auth_serv.authenticate_client(credentials.email, credentials.password)
    if client is None:
        raise HTTPException(401, "Identifiants invalides")
    return {"access_token": auth_serv.create_token(client), "token_type": "bearer"}