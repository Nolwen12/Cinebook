# CineBook

Projet de réservation de places de cinéma. Le dépôt contient le backend Symfony du groupe et le frontend React dans `frontend/`.

## Frontend

Consulter [frontend/README.md](frontend/README.md) pour l’installation, la configuration de la Gateway et les routes API utilisées. Le frontend peut tourner en mode démonstration sans backend, puis utiliser le JWT et les routes CineBook lorsque `VITE_API_URL` est défini.

```sh
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

## Backend

Le service backend existant se trouve dans `backend/`. Les nouvelles routes Catalogue et Réservation sont à documenter sous `/docs` dès qu’elles sont publiées ; les chemins attendus par l’interface sont consignés dans `frontend/README.md`.
