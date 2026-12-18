from database import get_connexion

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