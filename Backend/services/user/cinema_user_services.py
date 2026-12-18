from database import get_connexion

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