import { useState, type FormEvent } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from './useAuth';

const labels = {
  login: ['Content de vous revoir', 'Connectez-vous pour retrouver vos billets et vos réservations.', 'Se connecter'],
  register: ['Créer un compte', 'Inscrivez-vous pour réserver vos places.', 'Créer mon compte'],
  profile: ['Mon compte', '', 'Enregistrer'],
};

export function AccountForm({ mode }: { mode: keyof typeof labels }) {
  const { user, login, register, updateAccount, deleteAccount } = useAuth();
  const navigate = useNavigate();
  const { state } = useLocation();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [title, intro, action] = labels[mode];

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const name = String(form.get('nom') ?? '').trim();
    const email = String(form.get('email')).trim();
    const password = String(form.get('password') ?? '');
    setBusy(true); setError(''); setMessage('');
    try {
      if (mode === 'login') {
        await login(email, password);
        navigate(state?.from ?? '/bookings', { replace: true, state: { selected: state?.selected } });
      } else if (mode === 'register') {
        await register(name, email, password);
        setMessage('Compte créé. Vous pouvez vous connecter.');
      } else {
        await updateAccount(name, email);
        setMessage('Modifications enregistrées.');
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Opération impossible.');
    } finally { setBusy(false); }
  }

  async function remove() {
    if (!window.confirm('Supprimer définitivement votre compte CineBook ?')) return;
    setBusy(true); setMessage('');
    try { await deleteAccount(); navigate('/'); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Suppression impossible.'); }
    finally { setBusy(false); }
  }

  return <section className="auth section-wrap"><div className="auth-card">
    <img className="auth-logo" src="/assets/cinebook/logo-wordmark.png" alt="CineBook" />
    <h1>{title}</h1><p>{intro || user?.email}</p>
    {error && <p className="form-error" role="alert">{error}</p>}
    {message && <p className="success-message">{message}</p>}
    <form onSubmit={submit}>
      {mode !== 'login' && <label>Nom<input name="nom" defaultValue={mode === 'profile' ? user?.name : ''} autoComplete="name" maxLength={100} pattern=".*\S.*" required /></label>}
      <label>Email<input name="email" type="email" defaultValue={mode === 'profile' ? user?.email : ''} placeholder="vous@exemple.fr" autoComplete="email" required /></label>
      {mode !== 'profile' && <label>Mot de passe<input name="password" type="password" placeholder="••••••••"
        autoComplete={mode === 'register' ? 'new-password' : 'current-password'}
        minLength={mode === 'register' ? 8 : undefined} maxLength={mode === 'register' ? 72 : undefined} required /></label>}
      <button className="button button-primary" disabled={busy}>{busy ? 'En cours…' : action}</button>
    </form>
    {mode === 'login' && <p className="auth-foot">Pas encore de compte ? <Link to="/register" state={state}>Créer un compte</Link></p>}
    {mode === 'register' && <p className="auth-foot">Déjà inscrit ? <Link to="/login" state={state}>Se connecter</Link></p>}
    {mode === 'profile' && <button className="text-link danger-link" disabled={busy} onClick={remove}>Supprimer mon compte</button>}
  </div></section>;
}
