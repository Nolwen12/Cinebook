from database import get_connexion
from shemas.place import PlaceCreate, PlaceUpdate


def read_all_place():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, numero, id_salle FROM place")
    places = cursor.fetchall()
    cursor.close()
    conn.close()
    return places


def read_place(id_place: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, numero, id_salle FROM place WHERE id = %s", (id_place,)
    )
    place = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return place


def read_places_by_salle(id_salle: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, numero, id_salle FROM place WHERE id_salle = %s", (id_salle,)
    )
    places = cursor.fetchall()
    cursor.close()
    conn.close()
    return places


def create_place(data: PlaceCreate):
    # Erreur d'intégrité si id_salle n'existe pas
    # ou si le numero existe déjà dans cette salle (UNIQUE id_salle + numero)
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO place (numero, id_salle) VALUES (%s, %s)",
        (data.numero, data.id_salle),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_place(id_place: int, data: PlaceUpdate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE place SET numero = COALESCE(%s, numero), id_salle = COALESCE(%s, id_salle) WHERE id = %s",
        (data.numero, data.id_salle, id_place),
    )
    conn.commit()
    modifie = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return modifie


def delete_place(id_place: int):
    # Refusé par la base si des réservations sont liées à cette place
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM place WHERE id = %s", (id_place,))
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime