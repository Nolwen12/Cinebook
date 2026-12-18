# CineBook

Le site React appelle l'API FastAPI pour gérer le catalogue, les comptes, les réservations et la messagerie. Les commandes ci-dessous se lancent dans PowerShell, depuis la racine de CineBook, sans Docker Compose.

## Préparer MySQL

Pour une installation neuve, crée une base MySQL 8 vide et importe `cinebook.sql` dans cette base. Ne réimporte pas ce fichier dans une base existante : il supprime les tables avant de les recréer. Si seule la table `messages` manque, exécute uniquement le bloc `CREATE TABLE IF NOT EXISTS messages` du script.

Crée un fichier `.env` à la racine du dépôt. Renseigne les valeurs de ton serveur et utilise une clé JWT aléatoire privée. Ne publie pas ce fichier.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=cinebook
DB_USER=cinebook
DB_PASSWORD=
JWT_SECRET=
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
```

Tu peux aussi utiliser `DATABASE_URL` à la place des cinq paramètres `DB_*`. Elle est prioritaire et doit utiliser le pilote `mysql+pymysql`. Sans configuration MySQL à la racine, le serveur cherche l'ancien fichier `.env` dans `Backend/messageries`, puis dans `messageries`. Sans clé JWT, une clé temporaire est générée au démarrage pour le développement local. Les jetons deviennent alors invalides à chaque redémarrage. Fournis une clé stable et commune avant tout déploiement.

## Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Ouvre [Swagger](http://127.0.0.1:8000/docs). Les routes sont regroupées sous `/api`. L'inscription crée un client, jamais un administrateur. Le responsable de la base doit attribuer le rôle `admin` à un compte autorisé, puis ce compte doit se reconnecter. Pour tester les réservations sur une base vide, crée un cinéma, une salle, des places, un film et une séance dans cette salle.

Une place est bloquée pendant cinq minutes. Un seul client peut la retenir pour une séance. Après expiration, elle redevient disponible. La confirmation doit venir du propriétaire avant l'expiration.

Pour les notifications, démarre RabbitMQ et suis les [instructions de messagerie](Backend/messageries/README.md). Les messages sont conservés dans MySQL même si le consommateur n'est pas lancé.

## Frontend

Dans un deuxième terminal, avec Node.js 22.12 ou plus récent :

```sh
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Ouvre [CineBook](http://localhost:5173). Vérifie les paramètres du [frontend](frontend/README.md) si tu as déjà un fichier `.env.local`. L'API attend les requêtes du port 5173 sur localhost ou 127.0.0.1.

## Vérifications

Depuis la racine, exécute `python -m pytest Backend`, puis `npm --prefix frontend run build` et `npm --prefix frontend run lint`.
