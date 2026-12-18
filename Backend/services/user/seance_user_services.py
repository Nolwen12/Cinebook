from database import get_connexion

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