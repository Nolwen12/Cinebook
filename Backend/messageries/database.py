from sqlalchemy.engine import make_url
from sqlmodel import Session, create_engine
from sqlmodel.pool import StaticPool
from Backend.messageries.config import Settings


settings = Settings()
if settings.messagerie_demo and settings.database_url == "sqlite://": 
    # Les requêtes FastAPI doivent partager la même base en mémoire.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
else:
    if settings.messagerie_demo and settings.database_url != "sqlite:////tmp/messagerie-demo.db":
        raise RuntimeError("La démo exige la base SQLite temporaire dédiée.")
    url = make_url(settings.database_url)
    if settings.database_host:
        url = url.set(host=settings.database_host)
    engine = create_engine(url)


def get_session():
    with Session(engine) as session:
        yield session