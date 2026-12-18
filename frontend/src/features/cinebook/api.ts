export type CineMovie = {
  id: string;
  title: string;
  genre: string;
  duration: string;
  rating: string;
  description: string;
  accent: string;
  image: string;
  heroImage?: string;
  titleImage?: string;
  shows: CineShowtime[];
};

export type CineShowtime = { id: string; label: string; cinemaId?: string; room?: string; date?: string };
export type CinePlace = { id: string; label: string; available: boolean; category?: string };
export type CineCinema = { id: string; name: string; city: string };
export type CineUser = { id: string; name: string; email: string; role: 'user' | 'admin' };
export type CineBooking = { id: string; movie: string; date: string; time: string; seats: string[]; room: string; status: string; cover?: string };

const baseUrl = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');
const apiPrefix = (import.meta.env.VITE_API_PREFIX ?? '/api').replace(/\/$/, '');
const tokenKey = 'cinebook.token';
export const apiConfigured = Boolean(baseUrl);
export const storedToken = () => localStorage.getItem(tokenKey);
export const saveToken = (token: string | null) => token ? localStorage.setItem(tokenKey, token) : localStorage.removeItem(tokenKey);

export class ApiError extends Error {
  readonly status: number;
  constructor(message: string, status: number) { super(message); this.status = status; }
}

function value(source: Record<string, unknown>, ...keys: string[]) {
  for (const key of keys) if (source[key] !== undefined && source[key] !== null) return source[key];
  return undefined;
}
function text(source: Record<string, unknown>, keys: string[], fallback = '') {
  const found = value(source, ...keys);
  return found === undefined ? fallback : String(found);
}
function list(data: unknown, ...keys: string[]): Record<string, unknown>[] {
  let candidate = data;
  if (candidate && !Array.isArray(candidate) && typeof candidate === 'object') candidate = value(candidate as Record<string, unknown>, ...keys, 'items', 'data', 'results');
  return Array.isArray(candidate) ? candidate.filter((item): item is Record<string, unknown> => Boolean(item) && typeof item === 'object') : [];
}
async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set('Accept', 'application/json');
  if (init.body) headers.set('Content-Type', 'application/json');
  const token = storedToken();
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const response = await fetch(`${baseUrl}${apiPrefix}${path}`, { ...init, headers });
  const body = await response.json().catch(() => null) as unknown;
  if (!response.ok) {
    const data = body && typeof body === 'object' ? body as Record<string, unknown> : {};
    throw new ApiError(text(data, ['message', 'error', 'detail'], `Erreur serveur (${response.status}).`), response.status);
  }
  return body as T;
}

function normalizeCinema(raw: Record<string, unknown>): CineCinema {
  return { id: text(raw, ['id', 'id_cinema']), name: text(raw, ['nom_cinema', 'nom', 'name', 'titre'], 'Cinéma'), city: text(raw, ['ville', 'city']) };
}
function normalizeShowtime(raw: Record<string, unknown>): CineShowtime {
  const start = text(raw, ['heure_debut', 'heure', 'start_time', 'date_heure', 'date']);
  return { id: text(raw, ['id', 'id_seance']), label: start || 'Séance', cinemaId: text(raw, ['cinema_id', 'id_cinema']), room: text(raw, ['salle_nom', 'nom_salle', 'salle'], 'Salle'), date: text(raw, ['date', 'jour']) };
}
function normalizeFilm(raw: Record<string, unknown>): CineMovie {
  const id = text(raw, ['id', 'id_film']);
  const title = text(raw, ['titre_film', 'titre', 'title', 'nom'], 'Film');
  const duration = Number(value(raw, 'duree', 'duration'));
  const age = text(raw, ['age_minimum', 'classification', 'rating'], 'Tout public');
  return {
    id, title, genre: text(raw, ['genre', 'categorie'], 'Cinéma'),
    duration: duration ? `${Math.floor(duration / 60)}h ${String(duration % 60).padStart(2, '0')}` : text(raw, ['duration_label'], 'Durée à préciser'),
    rating: age, description: text(raw, ['synopsis', 'description'], 'Découvrez ce film et ses prochaines séances.'),
    accent: 'sand', image: text(raw, ['affiche_url', 'poster_url', 'image_url', 'affiche', 'poster'], '/assets/cinebook/dune.png'),
    shows: list(value(raw, 'seances', 'séances')).map(normalizeShowtime),
  };
}
function normalizePlace(raw: Record<string, unknown>): CinePlace {
  const status = text(raw, ['statut', 'status', 'etat', 'état']).toLowerCase();
  const availableValue = value(raw, 'disponible', 'available', 'is_available', 'libre');
  const available = typeof availableValue === 'boolean' ? availableValue : typeof availableValue === 'number' ? availableValue === 1 : typeof availableValue === 'string' ? ['true','1','oui','disponible','libre'].includes(availableValue.toLowerCase()) : !['occupee', 'occupée', 'reservee', 'réservée', 'indisponible', 'held', 'occupee'].includes(status);
  return { id: text(raw, ['id', 'id_place']), label: text(raw, ['numero_place', 'numero', 'numéro', 'label', 'nom_place', 'nom'], 'Place'), available, category: text(raw, ['categorie', 'type']) };
}
function normalizeBooking(raw: Record<string, unknown>): CineBooking {
  const film = value(raw, 'film', 'movie') as Record<string, unknown> | string | undefined;
  const seance = value(raw, 'seance', 'séance', 'showtime') as Record<string, unknown> | undefined;
  const rawSeats = value(raw, 'places', 'sieges', 'sièges', 'seats', 'place');
  const seatRows = Array.isArray(rawSeats) ? rawSeats : rawSeats && typeof rawSeats === 'object' ? [rawSeats as Record<string,unknown>] : [];
  const seats = seatRows.map(seat => text(seat, ['numero_place', 'numero', 'numéro', 'label', 'id_place', 'id']));
  const rawStatus = text(raw, ['statut', 'status'], 'Confirmée').toLowerCase();
  const status = rawStatus.includes('confirm') || rawStatus.includes('valid') ? 'Confirmée' : rawStatus.includes('attente') || rawStatus.includes('pending') ? 'En attente' : rawStatus;
  return {
    id: text(raw, ['id', 'id_reservation']),
    movie: typeof film === 'string' ? film : film ? text(film, ['titre_film', 'titre', 'title', 'nom'], 'Film') : text(raw, ['film_titre', 'film'], 'Film'),
    date: text(seance ?? raw, ['date', 'jour'], 'Date à préciser'),
    time: text(seance ?? raw, ['heure', 'heure_debut', 'start_time'], 'Horaire à préciser'),
    seats, room: text(seance ?? raw, ['salle_nom', 'nom_salle', 'salle'], 'Salle'),
    status,
    cover: typeof film === 'object' && film ? text(film as Record<string, unknown>, ['affiche_url', 'poster_url', 'image_url']) : undefined,
  };
}

export const api = {
  register: async (input: { name: string; email: string; password: string }) => request('/auth/register', { method: 'POST', body: JSON.stringify(input) }),
  async login(email: string, password: string) {
    const result = await request<Record<string, unknown>>('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
    const token = text(result, ['access_token', 'token', 'jwt']);
    if (!token) throw new ApiError('La réponse de connexion ne contient pas de JWT.', 502);
    saveToken(token);
    try { return await this.me(); }
    catch (error) { saveToken(null); throw error; }
  },
  me: async () => {
    const raw = await request<Record<string, unknown>>('/users/me');
    const user = (value(raw, 'user', 'data') ?? raw) as Record<string, unknown>;
    return { id: text(user, ['id']), name: text(user, ['name', 'nom']), email: text(user, ['email']), role: text(user, ['role', 'roles']).toLowerCase().includes('admin') ? 'admin' as const : 'user' as const };
  },
  updateMe: async (data: { name?: string; email?: string }) => request('/users/me', { method: 'PUT', body: JSON.stringify(data) }),
  deleteMe: async () => request('/users/me', { method: 'DELETE' }),
  films: async () => list(await request('/films'), 'films').map(normalizeFilm),
  film: async (id: string) => { const raw=await request<Record<string,unknown>>(`/films/${encodeURIComponent(id)}`); return normalizeFilm((value(raw,'film','data')??raw) as Record<string,unknown>); },
  cinemas: async () => list(await request('/cinemas'), 'cinemas').map(normalizeCinema),
  cinema: async (id: string) => { const raw=await request<Record<string,unknown>>(`/cinemas/${encodeURIComponent(id)}`); return normalizeCinema((value(raw,'cinema','data')??raw) as Record<string,unknown>); },
  showtimesByFilm: async (id: string) => list(await request(`/films/${encodeURIComponent(id)}/seances`), 'seances', 'séances').map(normalizeShowtime),
  showtimes: async () => list(await request('/seances'), 'seances', 'séances').map(normalizeShowtime),
  showtime: async (id: string) => normalizeShowtime((await request<Record<string, unknown>>(`/seances/${encodeURIComponent(id)}`)) as Record<string, unknown>),
  showtimePlaces: async (id: string) => list(await request(`/seances/${encodeURIComponent(id)}/places`), 'places').map(normalizePlace),
  holdPlace: async (idPlace: string, idSeance: string) => request<Record<string, unknown>>('/reservations', { method: 'POST', body: JSON.stringify({ id_place: idPlace, id_seance: idSeance }) }),
  confirmReservation: async (id: string) => request(`/reservations/${encodeURIComponent(id)}/confirmer`, { method: 'PATCH' }),
  cancelReservation: async (id: string) => request(`/reservations/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  myReservations: async () => list(await request('/reservations/me'), 'reservations').map(normalizeBooking),
  raw: (path: string) => request<unknown>(path),
  adminList: async (resource: string) => list(await request(`/admin/${resource}`), resource),
  adminCreate: async (resource: string, body: Record<string, unknown>) => request(`/admin/${resource}`, { method: 'POST', body: JSON.stringify(body) }),
  adminUpdate: async (resource: string, id: string, body: Record<string, unknown>) => request(`/admin/${resource}/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(body) }),
  adminDelete: async (resource: string, id: string) => request(`/admin/${resource}/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  adminReservations: async () => list(await request('/admin/reservations'), 'reservations').map(normalizeBooking),
  adminReservation: async (id: string) => request(`/admin/reservations/${encodeURIComponent(id)}`),
  adminDeleteReservation: async (id: string) => request(`/admin/reservations/${encodeURIComponent(id)}`, { method: 'DELETE' }),
};
