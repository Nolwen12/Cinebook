from pydantic import BaseModel, EmailStr

class ClientCreate(BaseModel):
    nom: str
    email: EmailStr
    password: str


class ClientResponse(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: str