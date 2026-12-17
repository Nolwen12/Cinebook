from database import get_connexion


def read_all_client():
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nom, email, role FROM client")
    clients = cursor.fetchall()
    cursor.close()
    conn.close()
    return clients


def read_client(id_client: int):
    conn = get_connexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nom, email, role FROM client WHERE id = %s", (id_client,)
    )
    client = cursor.fetchone()  # None si introuvable
    cursor.close()
    conn.close()
    return client


def create_client(nom: str, email: str, password_hash: str):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO client (nom, email, password_hash) VALUES (%s, %s, %s)",
        (nom, email, password_hash),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_client(id_client: int, nom: str, email: str):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE client SET nom = %s, email = %s WHERE id = %s",
        (nom, email, id_client),
    )
    conn.commit()
    modifie = cursor.rowcount > 0  # False si l'id n'existe pas
    cursor.close()
    conn.close()
    return modifie


def delete_client(id_client: int):
    conn = get_connexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM client WHERE id = %s", (id_client,))
    conn.commit()
    supprime = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return supprime