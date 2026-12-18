from database import get_connexion

def read_all_reservation():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT  id, id_client, id_place, id_seance, statut , date_creation, date_expiration FROM reservation")
    reservation = cursor.fetchall()
    cursor.close()
    conn.close()
    return reservation


def read_one_reservation(reservation_id: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, id_client, id_place, id_seance, statut , date_creation, date_expiration FROM reservation WHERE id = %s", (reservation_id,))
    reservation = cursor.fetchone()
    cursor.close()
    conn.close()
    return reservation


def delete_reservation(reservation_id: int):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM reservation WHERE id = %s",
        (reservation_id,),
    )
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime