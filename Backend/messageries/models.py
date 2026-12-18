from datetime import datetime
from enum import Enum

from sqlalchemy import Text, func
from sqlmodel import SQLModel, Field


class Sender(str, Enum):
    user = "user"
    admin = "admin"


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id_message: int | None = Field(default=None, primary_key=True)
    id_utilisateur: int
    conversation_id: str = Field(max_length=36)
    sender: Sender
    content: str = Field(sa_type=Text)
    created_at: datetime | None = Field(
        default=None,
        nullable=False,
        sa_column_kwargs={"server_default": func.now()}
    )


class MessageCreate(SQLModel):
    content: str = Field(min_length=1, max_length=16000)


class MessageRead(SQLModel):
    id_message: int
    id_utilisateur: int
    conversation_id: str
    sender: Sender
    content: str
    created_at: datetime