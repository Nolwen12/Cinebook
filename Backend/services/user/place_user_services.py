from database import get_connexion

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