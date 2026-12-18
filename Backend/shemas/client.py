from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class ClientCreate(BaseModel):
    nom: str
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class ClientUpdate(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None


class ClientResponse(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"