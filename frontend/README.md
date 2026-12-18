# CineBook frontend

Interface React pour consulter les films, choisir une séance, sélectionner des places et gérer son compte ou ses réservations.

## Démarrer en local

```sh
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Avec Node.js 22.12+ et le serveur FastAPI en marche, ouvrir `http://localhost:5173` ou `http://127.0.0.1:5173` (origines autorisées par CORS). Sans configuration, le navigateur appelle **`http://localhost:8000/api`**. Les routes protégées utilisent le JWT reçu à la connexion dans `Authorization: Bearer …`. Un catalogue vide ou une erreur réseau ne bascule pas en démo.

Pour changer de serveur, copier `.env.example` dans `.env.local` et régler `VITE_API_URL` (origine sans `/api`) et `VITE_API_PREFIX` (`/api` par défaut). Pour explorer l’interface hors ligne, définir **`VITE_DEMO=true`** dans `.env.local` puis redémarrer Vite. La démo simule le catalogue, la connexion et les réservations ; l’inscription, l’administration et la messagerie nécessitent l’API. Supprimer cette variable pour revenir au serveur réel.

## Routes consommées

| Fonction | Méthodes et routes |
|---|---|
| Compte | `POST /auth/register` (`nom`, `email`, `password` de 8 à 72 caractères), `POST /auth/login`, `GET /users/me`, `PATCH /users/me` (`nom`, `email`), `DELETE /users/me` |
| Catalogue | `GET /cinemas`, `GET /films`, `GET /films/{id}`, `GET /films/{id}/seances` |
| Séances et places | `GET /seances`, `GET /seances/{id}`, `GET /seances/{id}/places` |
| Réservation | `POST /reservations` avec `{ "id_place": 1, "id_seance": 2 }` → `{ "id": 3 }`, `PATCH /reservations/{id}/confirmer`, `DELETE /reservations/{id}`, `GET /reservations/me` |
| Administration | Liste, création, modification (`PATCH`) et suppression sous `/admin/films`, `/admin/cinemas`, `/admin/salles`, `/admin/places`, `/admin/seances` ; `/admin/clients` sans création ; `/admin/reservations` en lecture et suppression uniquement |
| Messagerie | `GET /conversations` → liste d’identifiants, `POST /conversations` → premier message, `GET /conversations/{id}/messages`, `POST /conversations/{id}/messages` ; les deux envois utilisent `{ "content": "Bonjour" }` |

Depuis **Cinémas**, sélectionner un établissement filtre les films puis les séances par `id_cinema`. Les séances affichent `date_heure`, `salle_nom` et `prix`. Seules les places `libre` sont sélectionnables. Dans **Messages**, le client peut ouvrir une discussion ; les administrateurs consultent les discussions et y répondent. Utiliser « Actualiser » pour récupérer les nouveaux messages.

## Organisation

- `src/App.tsx` : routes et écrans du parcours
- `src/features/cinebook/api.ts` : appels HTTP, JWT et normalisation des réponses
- `src/features/cinebook/AuthContext.tsx` : session, connexion, inscription et opérations du compte
- `src/features/cinebook/` : formulaires, sélection des places, réservations, administration et messagerie
- `public/assets/cinebook/` : logo, affiches et visuels du hero

## Vérifier le code

```sh
npm run build
npm run lint
```

Pour vérifier le parcours, réserver deux places, retrouver la salle et les numéros dans **Mes réservations**, puis annuler une place. Le parcours crée un `hold` par place avant de les confirmer (`confirmed`), sans paiement. En cas d’échec partiel, l’interface tente de libérer les places non confirmées. Vérifier **Mes réservations** avant de réessayer : les places déjà confirmées y restent et les `hold` actifs peuvent être confirmés ou annulés.
