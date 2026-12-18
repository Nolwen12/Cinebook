from sqlmodel import Session, create_engine
from sqlmodel.pool import StaticPool
from Backend.config import database_url
from Backend.messageries.config import Settings


settings = Settings()
url = database_url()
if settings.messagerie_demo and str(url) == "sqlite://":
    # Les requêtes FastAPI doivent partager la même base en mémoire.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
else:
    if settings.messagerie_demo and str(url) != "sqlite:////tmp/messagerie-demo.db":
        raise RuntimeError("La démo exige la base SQLite temporaire dédiée.")
    engine = create_engine(url, pool_pre_ping=True)


def get_session():
    with Session(engine) as session:
        yield session