from Backend.database import get_connexion

SEANCES = (
    "SELECT s.id, s.date_heure, s.prix, s.id_film, s.id_salle, "
    "sa.nom AS salle_nom, sa.id_cinema FROM seance s JOIN salle sa ON sa.id = s.id_salle "
)

def read_all_seance():
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(SEANCES + "ORDER BY s.date_heure")
    seances = cursor.fetchall()
    cursor.close()
    conn.close()
    return seances


def read_seance(id_seance: int):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        SEANCES + "WHERE s.id = %s",
        (id_seance,),
    )
    seance = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return seance


def read_seances_by_film(id_film: int):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        SEANCES + "WHERE s.id_film = %s ORDER BY s.date_heure",
        (id_film,),
    )
    seances = cursor.fetchall()
    cursor.close()
    conn.close()
    return seances