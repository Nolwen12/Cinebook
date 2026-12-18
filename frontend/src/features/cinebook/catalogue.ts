import { api, apiConfigured, type CineMovie, type CinePlace } from './api';

function artwork(key: string) {
  return {
    image: `/assets/cinebook/${key}.png`,
    heroImage: `/assets/cinebook/hero-${key}.png`,
    titleImage: `/assets/cinebook/title-${key}.png`,
  };
}

const movies: CineMovie[] = [
  { id: 'dune', title: 'Dune : Troisième partie', genre: 'Science-fiction', duration: '2h 36', rating: '12+', description: 'Un voyage de sable, de pouvoir et de choix dans un univers qui dépasse les frontières.', accent: 'sand', ...artwork('dune'), shows: [{id:'demo-dune-1',label:'18:10',room:'Salle 2'},{id:'demo-dune-2',label:'20:45',room:'Salle 2'},{id:'demo-dune-3',label:'22:30',room:'Salle 2'}] },
  { id: 'perfect-days', title: 'You Can See Everything', genre: 'Drame', duration: '2h 04', rating: 'Tout public', description: 'Une chronique délicate, attentive aux détails qui rendent les journées singulières.', accent: 'blue', ...artwork('vision'), shows: [{id:'demo-vision-1',label:'17:20',room:'Salle 2'},{id:'demo-vision-2',label:'19:50',room:'Salle 2'}] },
  { id: 'past-lives', title: 'Avengers : Doomsday', genre: 'Action', duration: '2h 18', rating: '12+', description: 'Une équipe se reforme face à une menace qui dépasse tous les univers connus.', accent: 'rose', ...artwork('avengers'), shows: [{id:'demo-avengers-1',label:'16:00',room:'Salle 2'},{id:'demo-avengers-2',label:'18:30',room:'Salle 2'},{id:'demo-avengers-3',label:'21:00',room:'Salle 2'}] },
  { id: 'midnight', title: 'Jumanji', genre: 'Aventure', duration: '1h 52', rating: '12+', description: 'Une aventure qui commence lorsqu’un monde inconnu surgit au cœur de la ville.', accent: 'night', ...artwork('jumanji'), shows: [{id:'demo-jumanji-1',label:'19:10',room:'Salle 2'},{id:'demo-jumanji-2',label:'21:35',room:'Salle 2'}] },
];

export function cover(title: string) {
  return movies.find(movie => movie.title.toLowerCase() === title.toLowerCase());
}

function withArtwork(movie: CineMovie) {
  const match = cover(movie.title);
  return match ? { ...movie, image: match.image, heroImage: match.heroImage, titleImage: match.titleImage } : movie;
}

export async function catalogue() {
  return apiConfigured ? (await api.films()).map(withArtwork) : movies;
}

export async function cinemas() {
  return apiConfigured ? api.cinemas() : [{ id: 'demo-paris', name: 'CineBook Paris', address: 'Paris' }];
}

export async function programme() {
  const [sites, films, shows] = await Promise.all([cinemas(), catalogue(), apiConfigured ? api.showtimes() : []]);
  return { sites, films, shows };
}

async function film(id: string) {
  if (apiConfigured) return withArtwork(await api.film(id));
  const movie = movies.find(item => item.id === id);
  if (!movie) throw new Error('Film introuvable.');
  return movie;
}

export async function details(id: string) {
  const [movie, sites, shows] = await Promise.all([film(id), cinemas(), apiConfigured ? api.showtimesByFilm(id) : null]);
  return { movie, sites, shows: shows ?? movie.shows };
}

export async function seating(id: string, showId: string) {
  if (!showId) throw new Error('Séance manquante.');
  if (apiConfigured) {
    const [movie, show, places] = await Promise.all([film(id), api.showtime(showId), api.showtimePlaces(showId)]);
    if (show.filmId !== movie.id) throw new Error('La séance ne correspond pas au film.');
    return { movie, show, places };
  }
  const movie = await film(id);
  const show = movie.shows.find(item => item.id === showId);
  if (!show) throw new Error('Séance introuvable.');
  const places = Array.from({ length: 32 }, (_, index): CinePlace => {
    const label = `${String.fromCharCode(65 + Math.floor(index / 8))}${index % 8 + 1}`;
    return { id: label, label, available: !['B4', 'C5'].includes(label) };
  });
  return { movie, show: { ...show, price: 12 }, places };
}
