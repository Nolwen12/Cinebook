from database import get_connexion
from shemas.seance import SeanceCreate, SeanceUpdate


def read_all_seance():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, date_heure, prix, id_film, id_salle FROM seance")
    seances = cursor.fetchall()
    cursor.close()
    conn.close()
    return seances


def read_seance(id_seance: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, date_heure, prix, id_film, id_salle FROM seance WHERE id = %s",
        (id_seance,),
    )
    seance = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return seance


def read_seances_by_film(id_film: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, date_heure, prix, id_film, id_salle FROM seance "
        "WHERE id_film = %s ORDER BY date_heure",
        (id_film,),
    )
    seances = cursor.fetchall()
    cursor.close()
    conn.close()
    return seances


def create_seance(data: SeanceCreate):
    # Erreur d'intégrité si id_film ou id_salle n'existe pas
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO seance (date_heure, prix, id_film, id_salle) "
        "VALUES (%s, %s, %s, %s)",
        (data.date_heure, data.prix, data.id_film, data.id_salle),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_seance(id_seance: int, data: SeanceUpdate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE seance SET date_heure = COALESCE(%s, date_heure), prix = COALESCE(%s, prix), "
        "id_film = COALESCE(%s, id_film), id_salle = COALESCE(%s, id_salle) WHERE id = %s",
        (data.date_heure, data.prix, data.id_film, data.id_salle, id_seance),
    )
    conn.commit()
    modifie = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return modifie


def delete_seance(id_seance: int):
    # Refusé par la base si des réservations sont liées à cette séance
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM seance WHERE id = %s", (id_seance,))
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime