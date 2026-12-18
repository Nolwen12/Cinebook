# La messagerie de CineBook

Un client ouvre une discussion avec son premier message. Il retrouve ensuite les réponses de l'équipe dans la même conversation. Un administrateur peut répondre à tous les clients, mais ne peut pas ouvrir de discussion à leur place.

## Utiliser la messagerie avec CineBook

Suis les [étapes de lancement](../../README.md) depuis la racine du projet. La messagerie utilise la même base MySQL et le même jeton de connexion que les réservations.

Dans [Swagger](http://127.0.0.1:8000/docs), connecte-toi avec `POST /api/auth/login`. Copie la valeur de `access_token` dans "Authorize". Utilise seulement ton propre jeton et ne le partage pas.

1. Envoie `{"content": "Bonjour, où est mon billet ?"}` avec `POST /api/conversations`.
2. Retrouve tes discussions avec `GET /api/conversations`.
3. Lis l'historique avec `GET /api/conversations/{conversation_id}/messages`.
4. Pour répondre, utilise `POST /api/conversations/{conversation_id}/messages` avec le même identifiant et ton texte dans `content`.

## Suivre les notifications

Après l'enregistrement, FastAPI répond au navigateur puis publie une notification dans la file `notifications_messages` de RabbitMQ. Le texte reste dans MySQL. Si RabbitMQ est indisponible, l'API journalise l'échec sans réessayer l'envoi.

Dans un autre terminal, lance le consommateur pour afficher les notifications :

```powershell
.\.venv\Scripts\Activate.ps1
python -m Backend.messageries.receive
```

## Essayer sans compte

La démo indépendante se lance avec `python -m Backend.messageries.demo`. Ouvre [Swagger sur le port 8002](http://127.0.0.1:8002/docs). Les routes commencent par `/conversations`, sans `/api`. Choisis `client1` pour écrire, `admin` pour répondre et `client2` pour vérifier que les autres clients ne voient pas la discussion.

N'utilise que des données fictives. La démo stocke les échanges en mémoire et les efface à l'arrêt du serveur. Pour suivre ses notifications, définis `$env:RABBITMQ_QUEUE = "notifications_demo"` dans le terminal du consommateur avant de le lancer.
