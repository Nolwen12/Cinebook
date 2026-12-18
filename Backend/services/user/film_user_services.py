from database import get_connexion

def read_all_film():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, titre, description, duree FROM film")
    film = cursor.fetchall()
    cursor.close()
    conn.close()
    return film


def read_one_film(film_id: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, titre, description, duree FROM film WHERE id = %s", (film_id,))
    film = cursor.fetchone()
    cursor.close()
    conn.close()
    return film