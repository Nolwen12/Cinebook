# CineBook frontend

Interface React pour consulter les films, choisir une séance, sélectionner des places et gérer son compte ou ses réservations.

## Démarrer en local

```sh
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

Définir `VITE_API_URL` dans `.env.local` avec l’origine du backend, puis vérifier que le backend autorise l’origine Vite en CORS. `VITE_API_PREFIX` vaut `/api` par défaut. Utiliser une chaîne vide si la Gateway expose les routes directement à la racine.

Sans `VITE_API_URL`, les pages films, séances et réservations utilisent les données de démonstration locales. Une fois l’origine définie, l’application appelle l’API et transmet le JWT en `Authorization: Bearer …`.

## Routes consommées

| Fonction | Méthodes et routes |
|---|---|
| Compte | `POST /auth/register`, `POST /auth/login`, `GET /users/me`, `PUT /users/me`, `DELETE /users/me` |
| Catalogue | `GET /cinemas`, `GET /cinemas/{id}`, `GET /films`, `GET /films/{id}`, `GET /films/{id}/seances` |
| Séances et places | `GET /seances`, `GET /seances/{id}`, `GET /seances/{id}/places` |
| Réservation | `POST /reservations` avec `{ "id_place": "…", "id_seance": "…" }`, `PATCH /reservations/{id}/confirmer`, `DELETE /reservations/{id}`, `GET /reservations/me` |
| Administration | CRUD sous `/admin/films`, `/admin/cinemas`, `/admin/salles`, `/admin/places`, `/admin/seances`, `/admin/clients`; les modifications utilisent `PATCH`; lecture/suppression sous `/admin/reservations` |

Les chemins sont préfixés par `VITE_API_PREFIX`. Le format des réponses reste à synchroniser avec les schémas publiés dans `/docs`. Le mapping des champs de l’API vers les modèles d’interface est regroupé dans `src/features/cinebook/api.ts`.

## Organisation

- `src/App.tsx` : routes et écrans du parcours
- `src/features/cinebook/api.ts` : appels HTTP, JWT et normalisation des réponses
- `src/features/cinebook/AuthContext.tsx` : session, connexion, inscription et opérations du compte
- `src/features/cinebook/README.md` : notes d’intégration
- `public/assets/cinebook/` : logo, affiches et visuels du hero

## Vérifier le code

```sh
npm run build
npm run lint
```

Le parcours de réservation crée un hold pour chaque place sélectionnée, puis confirme les réservations reçues du backend. Le frontend ne simule pas de paiement.
