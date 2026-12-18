from contextlib import asynccontextmanager
from fastapi import FastAPI

from Backend.messageries.database import engine, settings
from Backend.messageries.models import Message
from Backend.messageries.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):

    try:
        if settings.messagerie_demo:
            Message.metadata.create_all(engine)

        with engine.connect() as connexion:
            connexion.exec_driver_sql("SELECT 1 FROM messages LIMIT 0")

        print("Connexion à la base de données réussie")

        yield

    finally:
        engine.dispose()
        print("Connexion à la base fermée")


app = FastAPI(
    title="CineBook - Messagerie" + (" (démo)" if settings.messagerie_demo else ""),
    description=(
        "Données fictives uniquement. Choisis un profil pour chaque requête."
        if settings.messagerie_demo else "Service de messagerie entre utilisateurs et administrateurs"
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(router)