from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def verifier_taille_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Le mot de passe dépasse 72 octets.")
        return value


class ClientCreate(LoginRequest):
    nom: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=72)


class ClientUpdate(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None


class ClientResponse(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"