export type CineMovie = {
  id: string; title: string; genre: string; duration: string; rating: string;
  description: string; accent: string; image: string; heroImage?: string;
  titleImage?: string; shows: CineShowtime[];
};
export type CineShowtime = {
  id: string; label: string; filmId?: string; cinemaId?: string; room?: string; date?: string; price?: number;
};
export type CinePlace = { id: string; label: string; available: boolean };
export type CineCinema = { id: string; name: string; address: string };
export type CineUser = { id: string; name: string; email: string; role: 'user' | 'admin' };
export type CineBooking = {
  id: string; movie: string; date: string; time: string; seats: string[]; room: string;
  status: 'hold' | 'confirmed'; price?: number; expires?: string | null;
};
export type Message = {
  id_message: number; id_utilisateur: number; conversation_id: string;
  sender: 'user' | 'admin'; content: string; created_at: string;
};
type Film = { id: number; titre: string; description: string | null; duree: number };
type Cinema = { id: number; nom: string; adresse: string | null };
type Seance = {
  id: number; date_heure: string; id_film: number; id_cinema: number; salle_nom: string; prix: string;
};
type Place = { id: number; numero: string; statut: 'libre' | 'hold' | 'confirmed' };
type Reservation = {
  id: number; film: string; date_heure: string; place: string; salle_nom: string;
  statut: CineBooking['status']; prix: string; date_expiration: string | null;
};
export type AdminItem = { id: number } & Record<string, unknown>;
export type Resource = 'films' | 'cinemas' | 'salles' | 'places' | 'seances' | 'clients' | 'reservations';

const baseUrl = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '');
const apiPrefix = (import.meta.env.VITE_API_PREFIX ?? '/api').replace(/\/$/, '');
export const apiConfigured = import.meta.env.VITE_DEMO !== 'true' && Boolean(baseUrl);
const tokenKey = 'cinebook.token';
export const storedToken = () => localStorage.getItem(tokenKey);
export const saveToken = (token: string | null) => token ? localStorage.setItem(tokenKey, token) : localStorage.removeItem(tokenKey);

export class ApiError extends Error {
  readonly status: number;
  constructor(message: string, status: number) { super(message); this.status = status; }
}

async function request<T>(path: string, method = 'GET', data?: unknown): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' });
  if (data !== undefined) headers.set('Content-Type', 'application/json');
  const token = storedToken();
  if (token && !path.startsWith('/auth/')) headers.set('Authorization', `Bearer ${token}`);
  const response = await fetch(`${baseUrl}${apiPrefix}${path}`, { method, headers, body: JSON.stringify(data) });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail ?? body?.message;
    const message = Array.isArray(detail)
      ? detail.map(issue => `${issue.loc?.at(-1) ?? 'Champ'} : ${issue.msg}`).join(' · ')
      : detail;
    throw new ApiError(message || `Erreur serveur (${response.status}).`, response.status);
  }
  return body;
}

function schedule(value: string) {
  const start = new Date(value);
  return {
    date: start.toLocaleDateString('fr-FR'),
    time: start.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }),
  };
}

function normalizeShowtime(raw: Seance): CineShowtime {
  const { date, time } = schedule(raw.date_heure);
  return {
    id: String(raw.id), filmId: String(raw.id_film), cinemaId: String(raw.id_cinema),
    label: time, date, room: raw.salle_nom, price: Number(raw.prix),
  };
}

function normalizeFilm(raw: Film): CineMovie {
  return {
    id: String(raw.id), title: raw.titre, genre: 'Cinéma', rating: '',
    duration: `${Math.floor(raw.duree / 60)}h ${String(raw.duree % 60).padStart(2, '0')}`,
    description: raw.description ?? '', accent: 'sand', image: '/cinebook.svg', shows: [],
  };
}

export const api = {
  register: ({ name, email, password }: { name: string; email: string; password: string }) =>
    request('/auth/register', 'POST', { nom: name.trim(), email, password }),
  async login(email: string, password: string) {
    const result = await request<{ access_token: string }>('/auth/login', 'POST', { email, password });
    if (!result.access_token) throw new ApiError('Jeton de connexion manquant.', 502);
    saveToken(result.access_token);
    try { return await this.me(); }
    catch (error) { saveToken(null); throw error; }
  },
  async me(): Promise<CineUser> {
    const user = await request<{ id: number; nom: string; email: string; role: string }>('/users/me');
    return { id: String(user.id), name: user.nom, email: user.email, role: user.role === 'admin' ? 'admin' : 'user' };
  },
  updateMe: ({ name, email }: { name: string; email: string }) => request('/users/me', 'PATCH', { nom: name.trim(), email }),
  deleteMe: () => request('/users/me', 'DELETE'),
  films: async () => (await request<Film[]>('/films')).map(normalizeFilm),
  film: async (id: string) => normalizeFilm(await request<Film>(`/films/${encodeURIComponent(id)}`)),
  cinemas: async (): Promise<CineCinema[]> => (await request<Cinema[]>('/cinemas')).map(cinema => ({
    id: String(cinema.id), name: cinema.nom, address: cinema.adresse ?? '',
  })),
  showtimesByFilm: async (id: string) => (await request<Seance[]>(`/films/${encodeURIComponent(id)}/seances`)).map(normalizeShowtime),
  showtimes: async () => (await request<Seance[]>('/seances')).map(normalizeShowtime),
  showtime: async (id: string) => normalizeShowtime(await request<Seance>(`/seances/${encodeURIComponent(id)}`)),
  showtimePlaces: async (id: string): Promise<CinePlace[]> =>
    (await request<Place[]>(`/seances/${encodeURIComponent(id)}/places`)).map(place => ({
      id: String(place.id), label: place.numero, available: place.statut === 'libre',
    })),
  holdPlace: (place: string, show: string) => request<{ id: number }>('/reservations', 'POST', {
    id_place: Number(place), id_seance: Number(show),
  }),
  confirmReservation: (id: string) => request(`/reservations/${encodeURIComponent(id)}/confirmer`, 'PATCH'),
  cancelReservation: (id: string) => request(`/reservations/${encodeURIComponent(id)}`, 'DELETE'),
  myReservations: async (): Promise<CineBooking[]> =>
    (await request<Reservation[]>('/reservations/me')).map(row => ({
      id: String(row.id), movie: row.film, ...schedule(row.date_heure), seats: [row.place],
      room: row.salle_nom, status: row.statut, price: Number(row.prix), expires: row.date_expiration,
    })),
  adminList: (resource: Resource) => request<AdminItem[]>(`/admin/${resource}`),
  adminCreate: (resource: Exclude<Resource, 'clients' | 'reservations'>, body: Record<string, unknown>) =>
    request(`/admin/${resource}`, 'POST', body),
  adminUpdate: (resource: Exclude<Resource, 'reservations'>, id: number, body: Record<string, unknown>) =>
    request(`/admin/${resource}/${id}`, 'PATCH', body),
  adminDelete: (resource: Resource, id: number) => request(`/admin/${resource}/${id}`, 'DELETE'),
  conversations: () => request<string[]>('/conversations'),
  startConversation: (content: string) => request<Message>('/conversations', 'POST', { content }),
  messages: (id: string) => request<Message[]>(`/conversations/${encodeURIComponent(id)}/messages`),
  reply: (id: string, content: string) => request<Message>(`/conversations/${encodeURIComponent(id)}/messages`, 'POST', { content }),
};
