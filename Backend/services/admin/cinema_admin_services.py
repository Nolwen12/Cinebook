from database import get_connexion
from shemas.cinema import CinemaCreate, CinemaUpdate


def read_all_cinema():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nom, adresse FROM cinema")
    cinemas = cursor.fetchall()
    cursor.close()
    conn.close()
    return cinemas


def read_cinema(id_cinema: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nom, adresse FROM cinema WHERE id = %s", (id_cinema,)
    )
    cinema = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return cinema


def create_cinema(data: CinemaCreate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cinema (nom, adresse) VALUES (%s, %s)",
        (data.nom, data.adresse),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_cinema(id_cinema: int, data: CinemaUpdate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cinema SET nom = COALESCE(%s, nom), adresse = COALESCE(%s, adresse) WHERE id = %s",
        (data.nom, data.adresse, id_cinema),
    )
    conn.commit()
    modifie = cursor.rowcount > 0  # False si l'id n'existe pas
    cursor.close()
    conn.close()
    return modifie


def delete_cinema(id_cinema: int):
    # Refusé par la base si des salles sont liées à ce cinéma (erreur d'intégrité)
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cinema WHERE id = %s", (id_cinema,))
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime