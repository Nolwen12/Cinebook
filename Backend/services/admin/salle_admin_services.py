from database import get_connexion
from shemas.salle import SalleCreate, SalleUpdate


def read_all_salle():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nom, id_cinema FROM salle")
    salles = cursor.fetchall()
    cursor.close()
    conn.close()
    return salles


def read_salle(id_salle: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nom, id_cinema FROM salle WHERE id = %s", (id_salle,)
    )
    salle = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return salle


def read_salles_by_cinema(id_cinema: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nom, id_cinema FROM salle WHERE id_cinema = %s", (id_cinema,)
    )
    salles = cursor.fetchall()
    cursor.close()
    conn.close()
    return salles


def create_salle(data: SalleCreate):
    # Erreur d'intégrité si id_cinema n'existe pas
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO salle (nom, id_cinema) VALUES (%s, %s)",
        (data.nom, data.id_cinema),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_salle(id_salle: int, data: SalleUpdate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE salle SET nom = COALESCE(%s, nom), id_cinema = COALESCE(%s, id_cinema) WHERE id = %s",
        (data.nom, data.id_cinema, id_salle),
    )
    conn.commit()
    modifie = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return modifie


def delete_salle(id_salle: int):
    # Refusé par la base si des places ou des séances sont liées à cette salle
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM salle WHERE id = %s", (id_salle,))
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime