import { useCallback, useEffect, useState, type ReactNode } from 'react';
import { BrowserRouter, Link, Route, Routes, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { UserRound, ArrowRight, ChevronLeft, Film, Menu, Search, X } from 'lucide-react';
import { apiConfigured, type CineMovie, type CineCinema } from './features/cinebook/api';
import { AuthProvider } from './features/cinebook/AuthContext';
import { useAuth } from './features/cinebook/useAuth';
import { useData } from './features/cinebook/useData';
import { catalogue, programme, details } from './features/cinebook/catalogue';
import { AccountForm } from './features/cinebook/AccountForm';
import { Seats, Bookings } from './features/cinebook/Reservations';
import { AdminPage } from './features/cinebook/AdminPage';
import { Messages } from './features/cinebook/Messages';
import './index.css';

function Header() {
  const { pathname } = useLocation();
  const [open, setOpen] = useState(false);
  const { user, logout } = useAuth();
  return <header className={pathname === '/' ? 'site-header home-header' : 'site-header'}>
    <Link className="brand" to="/"><img className="brand-logo" src="/assets/cinebook/logo-wordmark.png" alt="CineBook" /></Link>
    <nav className={open ? 'nav-links is-open' : 'nav-links'}>
      <Link className={pathname === '/' ? 'active' : ''} to="/">Accueil</Link>
      <Link className={pathname.startsWith('/films') ? 'active' : ''} to="/films">Films</Link>
      <Link to="/cinemas">Cinémas</Link><Link to="/bookings">Mes réservations</Link>
      {user && apiConfigured && <Link to="/messages">Messages</Link>}
      {user?.role === 'admin' && <Link to="/admin">Administration</Link>}
    </nav>
    <div className="header-actions">
      <Link className="icon-link" to={user ? '/profile' : '/login'} aria-label="Mon compte"><UserRound size={18} /></Link>
      {user && <button className="text-link logout-link" onClick={logout}>Quitter</button>}
      <button className="menu-button" onClick={() => setOpen(!open)} aria-label="Menu">{open ? <X size={20} /> : <Menu size={20} />}</button>
    </div>
  </header>;
}

function Footer() {
  return <footer>
    <div className="footer-column footer-identity"><img className="footer-logo" src="/assets/cinebook/logo-wordmark.png" alt="CineBook" /><small>© 2026 CineBook</small></div>
    <div className="footer-column"><h3>CineBook</h3><nav><Link to="/films">Films</Link><Link to="/cinemas">Cinémas</Link><Link to="/bookings">Mes réservations</Link><Link to="/films">Rechercher</Link></nav></div>
    <div className="footer-column"><h3>Liens utiles</h3><nav><Link to="/profile">Mon compte</Link><Link to="/bookings">Mes billets</Link></nav></div>
    <div className="footer-column"><h3>Service client</h3><nav><Link to="/login">Se connecter</Link><Link to="/cinemas">Nos cinémas</Link><Link to="/messages">Nous contacter</Link></nav></div>
  </footer>;
}

function CatalogueRow({ films }: { films: CineMovie[] }) {
  return <div className="catalogue-row">{films.map(movie =>
    <Link className="catalogue-card" key={movie.id} to={`/films/${movie.id}`}>
      <img src={movie.image} alt={`Affiche de ${movie.title}`} /><span>{movie.title}</span>
    </Link>)}
  </div>;
}

function Home() {
  const [activeIndex, setActiveIndex] = useState(0);
  const { data, error } = useData(catalogue);
  useEffect(() => {
    if (!data || data.length < 2) return;
    const timer = window.setInterval(() => setActiveIndex(index => (index + 1) % data.length), 5000);
    return () => window.clearInterval(timer);
  }, [data]);
  const movie = data?.[activeIndex];
  if (!movie) return <section className="page-intro section-wrap"><h1>À l’affiche</h1><p>{error || (data ? 'Aucun film disponible.' : 'Chargement…')}</p></section>;
  const backgroundImage = movie.id === 'midnight' || !movie.heroImage ? 'none'
    : `linear-gradient(90deg,rgba(17,17,17,.88) 0%,rgba(17,17,17,.5) 48%,rgba(17,17,17,.12) 100%),url(${movie.heroImage})`;
  return <>
    <section className="hero hero-image" style={{ backgroundImage }}>
      <div className="hero-copy">
        <span className="hero-film-label">À l’affiche · {movie.genre}</span>
        {movie.titleImage ? <img className="hero-title-image" src={movie.titleImage} alt={movie.title} /> : <h1>{movie.title}</h1>}
        <p>{movie.description}</p>
        <div className="hero-actions"><Link className="button button-primary" to={`/films/${movie.id}`}>Voir le film <ArrowRight size={17} /></Link></div>
      </div>
    </section>
    <section className="featured section-wrap">
      <div className="section-heading"><h2>Les films à l’affiche</h2><Link className="text-link" to="/films">Tout voir <ArrowRight size={15} /></Link></div>
      <CatalogueRow films={data} />
    </section>
  </>;
}

function Films() {
  const [query, setQuery] = useState('');
  const { data, error } = useData(catalogue);
  const filtered = data?.filter(movie => `${movie.title} ${movie.genre}`.toLowerCase().includes(query.toLowerCase()));
  return <>
    <section className="page-intro section-wrap">
      <h1>Les dernières sorties</h1><p>Explorez les films disponibles et choisissez votre séance.</p>
      <label className="search-box"><Search size={18} /><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Rechercher un film" /></label>
      {!filtered?.length && <p>{error || (data ? 'Aucun film trouvé.' : 'Chargement…')}</p>}
    </section>
    <section className="section-wrap film-list">{filtered && <CatalogueRow films={filtered} />}</section>
  </>;
}

function Cinemas() {
  const { data, error } = useData(programme);
  const [selected, setSelected] = useState<CineCinema>();
  const films = data?.films.filter(movie => !apiConfigured ||
    data.shows.some(show => show.cinemaId === selected?.id && show.filmId === movie.id));
  return <>
    <section className="page-intro section-wrap">
      <h1>Nos cinémas</h1><p>Choisissez un cinéma pour retrouver les séances disponibles.</p>
      {!data?.sites.length && <p>{error || (data ? 'Aucun cinéma disponible.' : 'Chargement…')}</p>}
    </section>
    <section className="section-wrap cinema-layout">
      <div className="cinema-list">{data?.sites.map(site =>
        <button key={site.id} className={selected?.id === site.id ? 'cinema-item active' : 'cinema-item'} onClick={() => setSelected(site)}>
          <strong>{site.name}</strong><span>{site.address}</span>
        </button>)}
      </div>
      {selected && <article className="cinema-detail">
        <span className="hero-film-label">Cinéma sélectionné</span><h2>{selected.name}</h2><p>{selected.address}</p>
        <div className="cinema-list">{films?.map(movie =>
          <Link className="cinema-item" key={movie.id} to={`/films/${movie.id}?cinema=${selected.id}`}>{movie.title}<ArrowRight size={17} /></Link>)}
          {!films?.length && <p>Aucune séance disponible.</p>}
        </div>
      </article>}
    </section>
  </>;
}

function MovieDetails() {
  const { id = '' } = useParams();
  const [params] = useSearchParams();
  const site = params.get('cinema');
  const navigate = useNavigate();
  const { data, error } = useData(useCallback(() => details(id), [id]));
  if (!data) return <section className="page-intro section-wrap">{error || 'Chargement…'}</section>;
  const { movie, sites } = data;
  const shows = data.shows.filter(show => !apiConfigured || !site || show.cinemaId === site);
  return <section className="detail section-wrap">
    <button className="back-link" onClick={() => navigate(-1)}><ChevronLeft size={16} /> Retour aux films</button>
    <div className="detail-grid">
      <div className={`movie-poster detail-poster poster-${movie.accent}`} style={{ backgroundImage: `linear-gradient(180deg,rgba(0,0,0,.1),rgba(0,0,0,.78)),url(${movie.image})` }}>
        <Film size={64} strokeWidth={1.2} /><span>{movie.genre}</span>
      </div>
      <div className="detail-copy">
        <h1>{movie.title}</h1>
        <div className="movie-facts"><span>{movie.duration}</span>{movie.rating && <span>{movie.rating}</span>}<span>{movie.genre}</span></div>
        <p>{movie.description}</p>
        <div className="showtimes">
          <h2>Choisir une séance</h2>
          {site && <Link className="text-link" to={`/films/${movie.id}`}>Tous les cinémas</Link>}
          {!shows.length && <p>Aucune séance disponible.</p>}
          <div className="showtime-grid">{shows.map(show =>
            <Link className="showtime" key={show.id} to={`/films/${movie.id}/seats?seance=${show.id}`}>
              <span>{show.date} {show.label}</span>
              <small>{apiConfigured ? sites.find(item => item.id === show.cinemaId)?.name ?? `Cinéma #${show.cinemaId}` : sites[0]?.name} · {show.room} · {show.price ?? 12} €</small>
            </Link>)}
          </div>
        </div>
      </div>
    </div>
  </section>;
}

function Protected({ children, admin = false }: { children: ReactNode; admin?: boolean }) {
  const { user, ready } = useAuth();
  const { pathname, search } = useLocation();
  if (!ready) return <section className="page-intro section-wrap">Chargement…</section>;
  if (!user || (admin && user.role !== 'admin')) return <section className="page-intro section-wrap">
    <h1>{admin ? 'Accès réservé aux administrateurs' : 'Connectez-vous'}</h1>
    <Link className="button button-primary" state={{ from: pathname + search }} to="/login">Se connecter</Link>
  </section>;
  return <div key={user.id}>{children}</div>;
}

function Pages() {
  const location = useLocation();
  return <>
    <Header key={location.key} />
    <main>
      <Routes key={location.key}>
        <Route path="/" element={<Home />} />
        <Route path="/films" element={<Films />} />
        <Route path="/films/:id" element={<MovieDetails />} />
        <Route path="/films/:id/seats" element={<Seats />} />
        <Route path="/cinemas" element={<Cinemas />} />
        <Route path="/bookings" element={apiConfigured ? <Protected><Bookings /></Protected> : <Bookings />} />
        <Route path="/login" element={<AccountForm mode="login" />} />
        <Route path="/register" element={<AccountForm mode="register" />} />
        <Route path="/profile" element={<Protected><AccountForm mode="profile" /></Protected>} />
        <Route path="/admin" element={<Protected admin><AdminPage /></Protected>} />
        <Route path="/messages" element={apiConfigured ? <Protected><Messages /></Protected> : <section className="page-intro section-wrap">Messagerie indisponible en démo.</section>} />
        <Route path="*" element={<section className="not-found section-wrap"><span className="eyebrow">404</span><h1>Cette séance n’existe pas.</h1><Link className="button button-primary" to="/films">Retour aux films</Link></section>} />
      </Routes>
    </main>
    <Footer />
  </>;
}

export default function App() {
  return <AuthProvider><BrowserRouter><Pages /></BrowserRouter></AuthProvider>;
}
