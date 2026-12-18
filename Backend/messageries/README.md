# La messagerie de CineBook

Si un client ne reçoit pas son billet, il peut écrire à un administrateur depuis CineBook. Son premier message ouvre une conversation. Il peut ensuite y retrouver la réponse de l'administrateur et poursuivre la discussion.

Un client ne voit que ses propres conversations. Les administrateurs peuvent consulter toutes les conversations et y répondre.

La messagerie n'est pas encore reliée au service de connexion de CineBook. Les routes de l'API MySQL renvoient donc une erreur 503. En attendant, tu peux tester la messagerie sans JWT dans une démo locale.

## Essayer la messagerie sans JWT

Depuis la racine de CineBook, avec l'environnement virtuel activé, lance la démo locale :

```powershell
python -m messageries.demo
```

Cette commande ne modifie pas ton fichier `.env`. Les conversations restent en mémoire jusqu'à l'arrêt du serveur avec Ctrl+C. Ne lance pas la démo Docker en même temps, car elle utilise le même port.

Pour suivre les notifications avec ton serveur RabbitMQ local, ouvre un deuxième terminal, active le même environnement et lance :

```powershell
$env:RABBITMQ_QUEUE = "notifications_demo"
python -m messageries.receive
```

Ouvre [Swagger sur le port 8002](http://127.0.0.1:8002/docs). Clique sur "Try it out" dans chaque route pour choisir le profil.

1. Avec `client1`, envoie `{"content": "Bonjour, où est mon billet ?"}` dans `POST /conversations`. Copie le `conversation_id` de la réponse.
2. Avec `admin`, colle cet identifiant dans `POST /conversations/{conversation_id}/messages` et envoie une réponse.
3. Avec `client1`, utilise `GET /conversations/{conversation_id}/messages` pour lire la discussion. Avec `client2`, la même requête renvoie 404.

Utilise uniquement des données fictives : toute personne ayant accès à la démo peut choisir le profil administrateur. La démo utilise une base SQLite temporaire et la file RabbitMQ `notifications_demo`, sans se connecter à MySQL.

### Variante avec Docker Compose

```powershell
docker compose -f docker_compose.yaml up -d --build demo consommateur-demo
```

Pour voir les notifications, lance `docker compose -f docker_compose.yaml logs -f consommateur-demo`.
Pour arrêter la démo sans interrompre l'API MySQL, lance `docker compose -f docker_compose.yaml stop demo consommateur-demo`. Les conversations de démo disparaissent à l'arrêt du conteneur.

## Utiliser la base MySQL

Ouvre PowerShell à la racine du projet CineBook. Toutes les commandes ci-dessous se lancent depuis ce dossier.

Démarre MySQL et vérifie que la table `messages` existe déjà. Dans le fichier `messageries/.env`, indique l'adresse de connexion à ta base dans `DATABASE_URL`. Garde ce fichier sur ta machine, car il contient tes identifiants.

Pour lancer la messagerie, tu peux utiliser Docker Desktop ou démarrer les programmes Python toi-même. Choisis l'une des deux méthodes.

## Lancer avec Docker Desktop

Ouvre Docker Desktop, puis lance cette commande pour démarrer l'API, RabbitMQ et le programme qui reçoit les notifications :

powershell
docker compose -f docker_compose.yaml up -d --build


MySQL continue de tourner sur Windows. Pour y accéder depuis le conteneur, l'API utilise `host.docker.internal` à la place de `localhost`. Tu n'as pas besoin de modifier ton fichier `.env`.

Tu peux ouvrir [Swagger](http://127.0.0.1:8001/docs) pour consulter les routes et [RabbitMQ](http://127.0.0.1:15673) pour suivre la file `notifications_messages`. Si tu as déjà lancé le conteneur `rabbitmq-cinebook` sur le port 15672, tu n'y verras pas ces notifications. Docker Compose utilise sa propre instance de RabbitMQ.

Pour vérifier que les trois services tournent, lance :
`powershell
docker compose -f docker_compose.yaml ps


Pour voir les notifications au fur et à mesure de leur arrivée, utilise cette commande. Appuie sur Ctrl+C pour quitter l'affichage sans arrêter les services.

```powershell
docker compose -f docker_compose.yaml logs -f consommateur
```

Quand tu as terminé, tu peux arrêter les trois services sans supprimer les données de RabbitMQ :

```powershell
docker compose -f docker_compose.yaml down
```

## Lancer l'API générale de CineBook

Depuis la racine, avec MySQL démarré et la messagerie configurée :

```powershell
python -m uvicorn main:app --reload
```

Le [serveur général](../main.py) regroupe les routes dans [Swagger](http://127.0.0.1:8000/docs).
Chaque module prévu dans `routes/admin` et `routes/user` doit exposer un `APIRouter` nommé `router`.
Le serveur ajoute déjà `/admin` aux routes d'administration. Il attend `auth_routes.py` dans `routes/user`.
Au démarrage, il signale les modules absents et charge les autres.

## Lancer la messagerie seule avec Python

Si tu préfères lancer l'API sur ta machine, active ton environnement virtuel, installe les dépendances et démarre le serveur :

```powershell
python -m pip install -r messageries\requirements.txt
python -m uvicorn messageries.main:app --reload
```

Avec cette méthode, [Swagger](http://localhost:8000/docs) est disponible sur le port 8000.

Pour recevoir les notifications, démarre RabbitMQ. Par défaut, la messagerie le cherche sur `localhost` au port `5672`. Si ton serveur utilise une autre adresse ou un autre port, précise `RABBITMQ_HOST` et `RABBITMQ_PORT` dans `messageries/.env`.

Ouvre un deuxième terminal à la racine du projet, active le même environnement virtuel et lance le consommateur :

```powershell
python -m messageries.receive
```

## Comment se déroule une conversation ?

Le client envoie son premier message avec `POST /conversations`. L'API lui renvoie le message enregistré avec son identifiant de conversation. La route `GET /conversations` permet de retrouver les identifiants des conversations auxquelles il a accès.

Pour lire la discussion, le client ou l'administrateur utilise `GET /conversations/{conversation_id}/messages`. Pour répondre, il utilise `POST /conversations/{conversation_id}/messages`. Dans les deux cas, il remplace `{conversation_id}` par l'identifiant de la discussion.

## Que se passe-t-il après l'envoi ?

L'API enregistre le message dans MySQL, puis confirme l'enregistrement avec le code HTTP 201. FastAPI envoie ensuite une notification à RabbitMQ en arrière-plan. Le texte du message reste dans MySQL.

Le consommateur affiche dans le terminal à qui la notification est destinée. Pour l'instant, ces notifications ne s'affichent pas dans l'interface de CineBook.

Si RabbitMQ est indisponible au moment de l'envoi, le message reste dans la conversation, mais l'API ne tente pas de renvoyer la notification.

## Tester la messagerie

Les tests utilisent une base temporaire en mémoire. Ils vérifient notamment que le client et l'administrateur peuvent échanger et qu'un autre client ne peut pas répondre à leur place. Pour les lancer, utilise l'environnement Python du projet :

```powershell
python -m pytest messageries\tests
```
