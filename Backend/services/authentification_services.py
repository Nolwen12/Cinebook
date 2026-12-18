from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from Backend.config import SECRET_KEY, ALGORITHM, TOKEN_EXPIRE_MINUTES
from Backend.database import get_connexion
from Backend.services.admin.client_admin_services import create_client
from Backend.shemas.client import ClientCreate

security = HTTPBearer()


# ---------- Mot de passe ----------
def hash_password(password: str) -> str:
    # Renvoie une chaîne, pour la stocker dans la colonne password_hash (VARCHAR)
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


# ---------- Base de données ----------
def read_client_by_email(email: str):
    """Client avec son hash (usage interne : ne jamais renvoyer ce dictionnaire tel quel)."""
    
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nom, email, password_hash, role FROM client WHERE email = %s",
        (email,),
    )
    client = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return client


def register_client(data: ClientCreate):
    """Inscription. Le rôle n'est pas fourni : la base met 'user' par défaut.
    Lève IntegrityError si l'email existe déjà (la route renvoie alors un 409)."""
    
    return create_client(data, hash_password(data.password))


def authenticate_client(email: str, password: str):
    """Renvoie le client si l'email et le mot de passe sont bons, sinon None.
    Même résultat pour 'email inconnu' et 'mauvais mot de passe'."""
    
    client = read_client_by_email(email)
    if client is None or not verify_password(password, client["password_hash"]):
        return None
    return client


# ---------- JWT ----------
def create_token(client: dict) -> str:
    payload = {
        "sub": str(client["id"]),  # PyJWT exige une chaîne pour "sub"
        "role": client["role"],
        "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ---------- Dépendances FastAPI (pour les routes) ----------
def get_current_user(creds: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Client connecté, lu dans le token : {"id": ..., "role": ...}"""
    try:
        payload = jwt.decode(
            creds.credentials, SECRET_KEY, algorithms=[ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
        if payload["role"] not in ("user", "admin"):
            raise HTTPException(401, "Rôle invalide")
        return {"id": int(payload["sub"]), "role": payload["role"]}
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise HTTPException(401, "Token invalide ou expiré")


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(403, "Accès réservé aux admins")
    return user