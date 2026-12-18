import { useCallback, useState } from 'react';
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { ArrowRight, Check, ChevronLeft, Clock3, Ticket } from 'lucide-react';
import { api, apiConfigured, type CineBooking } from './api';
import { cover, seating } from './catalogue';
import { useAuth } from './useAuth';
import { useData } from './useData';

const euros = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' });

export function Seats() {
  const { id = '' } = useParams();
  const [params] = useSearchParams();
  const showId = params.get('seance') ?? '';
  const location = useLocation();
  const navigate = useNavigate();
  const { user, ready } = useAuth();
  const { data, error, refresh } = useData(useCallback(() => seating(id, showId), [id, showId]));
  const [selection, setSelection] = useState<string[]>(location.state?.selected ?? []);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState('');
  if (!data || error) return <section className="booking section-wrap">{error || 'Chargement…'}</section>;
  const { movie, show, places } = data;
  const selected = selection.filter(key => places.some(place => place.id === key && place.available));
  function toggle(key: string) {
    setSelection(selected.includes(key) ? selected.filter(item => item !== key) : [...selected, key]);
  }

  async function reserve() {
    if (!selected.length || busy) return;
    if (apiConfigured && !user) {
      navigate('/login', { state: { from: location.pathname + location.search, selected } });
      return;
    }
    const pending = new Set<string>();
    setBusy(true); setFailure('');
    try {
      if (apiConfigured) {
        for (const seat of selected) {
          const held = await api.holdPlace(seat, showId);
          if (!held.id) throw new Error('Identifiant de réservation manquant.');
          pending.add(String(held.id));
        }
        for (const reservation of pending) {
          await api.confirmReservation(reservation);
          pending.delete(reservation);
        }
      }
      navigate('/bookings', { state: { confirmed: true } });
    } catch (reason) {
      await Promise.allSettled(Array.from(pending, key => api.cancelReservation(key)));
      setSelection([]);
      setFailure(reason instanceof Error ? reason.message : 'Réservation impossible.');
      refresh();
    } finally { setBusy(false); }
  }

  return <section className="booking section-wrap">
    <button className="back-link" onClick={() => navigate(-1)}><ChevronLeft size={16} /> {movie.title}</button>
    <div className="booking-header">
      <div><span className="eyebrow">Réserver une place</span><h1>Choisissez vos sièges</h1>
        <p>{show.date} {show.label} · {show.room} · {euros.format(show.price ?? 0)}</p>
      </div>
      <div className="hold-note"><Clock3 size={16} /> Réservation temporaire</div>
    </div>
    {failure && <p className="form-error" role="alert">{failure} <Link to="/bookings">Vérifiez vos réservations avant de réessayer.</Link></p>}
    {selected.length !== selection.length && <p role="alert">Certaines places ne sont plus disponibles.</p>}
    <div className="seat-layout">
      <div className="screen">ÉCRAN</div>
      {!places.length && <p>Aucune place disponible.</p>}
      <div className="seat-grid">{places.map(seat =>
        <button key={seat.id} className={selected.includes(seat.id) ? 'seat selected' : `seat ${seat.available ? '' : 'taken'}`}
          disabled={!seat.available || busy} onClick={() => toggle(seat.id)} aria-label={`Place ${seat.label}`} aria-pressed={selected.includes(seat.id)}>{seat.label}</button>)}
      </div>
      <div className="seat-legend"><span><i className="legend-dot available" /> Libre</span><span><i className="legend-dot selected-dot" /> Votre sélection</span><span><i className="legend-dot taken-dot" /> Indisponible</span></div>
    </div>
    <div className="booking-summary">
      <div><span>{selected.length} place{selected.length > 1 ? 's' : ''}</span><strong>{euros.format(selected.length * (show.price ?? 0))}</strong></div>
      <button className="button button-primary" disabled={!ready || !selected.length || busy} onClick={reserve}>{busy ? 'Réservation…' : 'Réserver mes places'} <ArrowRight size={17} /></button>
    </div>
  </section>;
}

const demoBookings: CineBooking[] = [{ id: 'CB-2048', movie: 'Perfect Days', date: 'Ven. 18 avril', time: '19:50', seats: ['F8', 'F9'], room: 'Salle 2', status: 'confirmed' }];
const loadBookings = apiConfigured ? api.myReservations : async () => demoBookings;

export function Bookings() {
  const { data, error, refresh } = useData(loadBookings);
  const { state } = useLocation();
  const [removed, setRemoved] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState('');
  const bookings = data?.filter(item => !removed.includes(item.id));
  async function change(id: string, confirm: boolean) {
    setBusy(true); setFailure('');
    try {
      if (apiConfigured) {
        if (confirm) await api.confirmReservation(id);
        else await api.cancelReservation(id);
      }
      if (!confirm) setRemoved(current => [...current, id]);
    } catch (reason) { setFailure(reason instanceof Error ? reason.message : 'Opération impossible.'); }
    finally { refresh(); setBusy(false); }
  }
  return <>
    <section className="page-intro section-wrap">
      <h1>Mes réservations</h1><p>Retrouvez vos séances et vos billets au même endroit.</p>
      {state?.confirmed && !removed.length && <div className="success-message"><Check size={18} /> Vos places sont confirmées.</div>}
      {(error || failure) && <p className="form-error" role="alert">{error || failure}</p>}
    </section>
    <section className="section-wrap booking-list">
      {!bookings && !error && <p className="state-message">Chargement des réservations…</p>}
      {bookings?.map(booking => <article className="booking-card" key={booking.id}>
        <img className="booking-cover" src={cover(booking.movie)?.image ?? '/cinebook.svg'} alt="" />
        <div className="booking-main">
          <div><span className="status">{booking.status === 'hold' ? 'En attente' : 'Confirmée'}</span>
            <h2>{booking.movie}</h2><p>{booking.date} · {booking.time} · {booking.room} {booking.price !== undefined && euros.format(booking.price)}</p>
            {booking.expires && <p>À confirmer avant le {new Date(booking.expires).toLocaleString('fr-FR')}</p>}
          </div>
          <div className="booking-seats">{booking.seats.map(seat => <span key={seat}>{seat}</span>)}</div>
        </div>
        {booking.status === 'hold' && <button className="text-link" disabled={busy} onClick={() => change(booking.id, true)}>Confirmer</button>}
        <button className="text-link" disabled={busy} onClick={() => change(booking.id, false)}>Annuler</button>
      </article>)}
      {bookings?.length === 0 && <div className="empty-booking"><Ticket size={22} /><p>Aucune réservation pour le moment.</p><Link className="button button-secondary" to="/films">Parcourir les films</Link></div>}
    </section>
  </>;
}
