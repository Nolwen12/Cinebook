from database import get_connexion
from shemas.film import FilmCreate, FilmUpdate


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


def create_film(data : FilmCreate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO film(titre, description, duree) VALUES(%s, %s,  %s)",
        (data.titre, data.description, data.duree),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_film(film_id: int, data: FilmUpdate):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE film SET titre = COALESCE(%s, titre), "
        "description = COALESCE(%s, description), "
        "duree = COALESCE(%s, duree) WHERE id = %s",
        (data.titre, data.description, data.duree, film_id),
    )
    conn.commit()
    modifie = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return modifie


def delete_film(film_id: int):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM film WHERE id = %s",
        (film_id,),
    )
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime