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