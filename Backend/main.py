from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from Backend.messageries.main import lifespan
from Backend.messageries.routes import router as messagerie_router
from Backend.routes import auth_routes
from Backend.routes.admin import (
    cinema_admin_routes,
    client_admin_routes,
    film_admin_routes,
    place_admin_routes,
    reservation_admin_routes,
    salle_admin_routes,
    seance_admin_routes,
)
from Backend.routes.user import catalogue_user_routes, client_user_routes, reservation_user_routes


app = FastAPI(title="CineBook", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

for router in (
    auth_routes.router,
    catalogue_user_routes.router,
    client_user_routes.router,
    reservation_user_routes.router,
    cinema_admin_routes.router,
    client_admin_routes.router,
    film_admin_routes.router,
    place_admin_routes.router,
    reservation_admin_routes.router,
    salle_admin_routes.router,
    seance_admin_routes.router,
    messagerie_router,
):
    app.include_router(router, prefix="/api")
