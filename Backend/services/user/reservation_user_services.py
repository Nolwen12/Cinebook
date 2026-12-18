from Backend.database import get_connexion
from Backend.config import DUREE_HOLD_MINUTES

def read_places_seance(id_seance: int):
    """Places de la salle de la séance, avec leur statut calculé :
    libre, hold ou confirmed. 'libre' n'existe pas dans la base : c'est le cas
    d'une place sans réservation, ou dont le hold a expiré."""
    
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT p.id, p.numero, "
        "CASE "
        "  WHEN r.id IS NULL THEN 'libre' "
        "  WHEN r.statut = 'hold' AND r.date_expiration <= NOW() THEN 'libre' "
        "  ELSE r.statut "
        "END AS statut "
        "FROM seance s "
        "JOIN place p ON p.id_salle = s.id_salle "
        "LEFT JOIN reservation r ON r.id_place = p.id AND r.id_seance = s.id "
        "WHERE s.id = %s "
        "ORDER BY p.numero",
        (id_seance,),
    )
    places = cursor.fetchall()  
    cursor.close()
    conn.close()
    return places




def hold_place(id_client: int, id_place: int, id_seance: int):
    """Retient une place. Renvoie l'id de la réservation,
    ou None si la place n'appartient pas à la salle de la séance (ou n'existe pas).
    Lève IntegrityError si la place est déjà prise (la route renvoie alors un 409)."""
    
    with get_connexion() as conn, conn.cursor() as cursor:
        # Verrouiller la place avant de remplacer un hold expiré, même en cas de demandes simultanées.
        cursor.execute(
            "SELECT id_salle FROM place WHERE id = %s FOR UPDATE", (id_place,)
        )
        place = cursor.fetchone()
        if not place:
            return None
        cursor.execute(
            "SELECT id FROM seance WHERE id = %s AND id_salle = %s",
            (id_seance, place["id_salle"]),
        )
        if not cursor.fetchone():
            return None

        cursor.execute(
            "DELETE FROM reservation WHERE id_place = %s AND id_seance = %s "
            "AND statut = 'hold' AND date_expiration <= NOW()",
            (id_place, id_seance),
        )
        cursor.execute(
            "INSERT INTO reservation (id_client, id_place, id_seance, statut, date_expiration) "
            "VALUES (%s, %s, %s, 'hold', DATE_ADD(NOW(), INTERVAL %s MINUTE))",
            (id_client, id_place, id_seance, DUREE_HOLD_MINUTES),
        )
        conn.commit()
        return cursor.lastrowid


def confirmer_reservation(id_reservation: int, id_client: int):
    """Passe un hold en confirmed. Renvoie False si la réservation n'existe pas,
    n'appartient pas au client, est déjà confirmée ou a expiré."""
    
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE reservation SET statut = 'confirmed', date_expiration = NULL "
        "WHERE id = %s AND id_client = %s "
        "AND statut = 'hold' AND date_expiration > NOW()",
        (id_reservation, id_client),
    )
    conn.commit()
    confirme = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return confirme


def annuler_reservation(id_reservation: int, id_client: int):
    """Annule (supprime) une réservation du client, qu'elle soit hold ou confirmed.
    Renvoie False si elle n'existe pas ou n'appartient pas au client."""
   
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM reservation WHERE id = %s AND id_client = %s",
        (id_reservation, id_client),
    )
    conn.commit()
    annule = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return annule


def read_reservations_client(id_client: int):
    """Réservations du client (sans les holds expirés), avec film, date et place."""
    
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT r.id, r.statut, r.date_expiration, "
        "p.numero AS place, s.date_heure, s.prix, f.titre AS film, sa.nom AS salle_nom "
        "FROM reservation r "
        "JOIN place p ON p.id = r.id_place "
        "JOIN seance s ON s.id = r.id_seance "
        "JOIN salle sa ON sa.id = s.id_salle "
        "JOIN film f ON f.id = s.id_film "
        "WHERE r.id_client = %s "
        "AND NOT (r.statut = 'hold' AND r.date_expiration <= NOW()) "
        "ORDER BY s.date_heure",
        (id_client,),
    )
    reservations = cursor.fetchall()
    cursor.close()
    conn.close()
    return reservations


def liberer_holds_expires():
    """Supprime tous les holds expirés. Renvoie le nombre de lignes supprimées.
    A appeler périodiquement (tâche lancée dans le lifespan) ou depuis une route admin."""
    
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM reservation WHERE statut = 'hold' AND date_expiration <= NOW()"
    )
    conn.commit()
    nb = cursor.rowcount
    cursor.close()
    conn.close()
    return nb