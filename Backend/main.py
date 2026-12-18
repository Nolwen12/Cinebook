import logging
from importlib import import_module
from importlib.util import find_spec

from fastapi import FastAPI

from messageries.main import lifespan
from messageries.routes import router as messagerie_router



app = FastAPI(
    title="CineBook",
    description="API de réservation de places de cinéma et de messagerie.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(messagerie_router)

routes_admin = (
    "client_admin_routes",
    "film_admin_routes",
    "salle_admin_routes",
    "place_admin_routes",
    "seance_admin_routes",
    "cinema_admin_routes",
    "reservation_admin_routes",
)

routes_user = (
    "catalogue_user_routes",
    "client_user_routes",
    "reservation_user_routes",
    "auth_routes",
)


def ajouter_routeur(module: str, prefix: str = "") -> None:
    # Les modules arrivent séparément sur les branches de l'équipe.
    if find_spec(module) is None:
        logging.warning("Routeur CineBook absent : %s", module)
        return

    app.include_router(import_module(module).router, prefix=prefix)


for nom in routes_admin:
    ajouter_routeur(f"routes.admin.{nom}", prefix="/admin")

for nom in routes_user:
    ajouter_routeur(f"routes.user.{nom}")