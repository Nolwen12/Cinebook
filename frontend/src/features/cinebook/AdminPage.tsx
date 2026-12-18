import { useCallback, useState, type FormEvent } from 'react';
import { api, type AdminItem, type Resource } from './api';
import { useData } from './useData';

const fields = {
  films: ['titre', 'description', 'duree'],
  cinemas: ['nom', 'adresse'],
  salles: ['nom', 'id_cinema'],
  places: ['numero', 'id_salle'],
  seances: ['date_heure', 'prix', 'id_film', 'id_salle'],
  clients: ['nom', 'email'],
  reservations: [],
} as const;
type Field = typeof fields[Resource][number];
const labels: Record<Field, string> = {
  titre: 'Titre', description: 'Description', duree: 'Durée (minutes)', nom: 'Nom', adresse: 'Adresse',
  numero: 'Numéro', id_cinema: 'ID cinéma', id_salle: 'ID salle', id_film: 'ID film',
  date_heure: 'Date et heure', prix: 'Prix (€)', email: 'Email',
};

function fieldType(name: Field) {
  if (name === 'date_heure') return 'datetime-local';
  if (name === 'email') return 'email';
  if (name.startsWith('id_') || name === 'duree' || name === 'prix') return 'number';
  return 'text';
}

function AdminTable({ resource }: { resource: Resource }) {
  const { data, error, refresh } = useData(useCallback(() => api.adminList(resource), [resource]));
  const [editing, setEditing] = useState<AdminItem | 'new' | null>(null);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState('');
  const canAdd = resource !== 'clients' && resource !== 'reservations';
  const lengths: Partial<Record<Field, number>> = {
    titre: 255, nom: resource === 'salles' ? 50 : 100, adresse: 255, numero: 10,
  };
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editing || resource === 'reservations') return;
    const form = new FormData(event.currentTarget);
    const body: Record<string, unknown> = {};
    for (const name of fields[resource]) {
      const value = String(form.get(name)).trim();
      body[name] = fieldType(name) === 'number' ? Number(value) : value;
    }
    setBusy(true); setFailure('');
    try {
      if (editing !== 'new') await api.adminUpdate(resource, editing.id, body);
      else if (canAdd) await api.adminCreate(resource, body);
      setEditing(null); refresh();
    } catch (reason) { setFailure(reason instanceof Error ? reason.message : 'Enregistrement impossible.'); }
    finally { setBusy(false); }
  }
  async function remove(id: number) {
    if (!window.confirm(`Supprimer ${resource} #${id} ?`)) return;
    setBusy(true); setFailure('');
    try { await api.adminDelete(resource, id); refresh(); }
    catch (reason) { setFailure(reason instanceof Error ? reason.message : 'Suppression impossible.'); }
    finally { setBusy(false); }
  }
  return <>
    {(error || (!editing && failure)) && <p className="form-error" role="alert">{error || failure}</p>}
    <div className="admin-toolbar">
      <span>{data ? `${data.length} éléments` : !error && 'Chargement…'}</span>
      {canAdd && <button className="button button-primary" disabled={busy} onClick={() => { setEditing('new'); setFailure(''); }}>Ajouter</button>}
    </div>
    <div className="admin-list">
      {data?.map(item => <article className="admin-row" key={item.id}>
        <div>
          <strong>#{item.id} {String(item.titre ?? item.nom ?? item.numero ?? item.date_heure ?? item.statut ?? '')}</strong>
          <small>{Object.entries(item).filter(([key, value]) => key !== 'id' && value != null)
            .map(([key, value]) => `${key.replaceAll('_', ' ')} : ${value}`).join(' · ')}</small>
        </div>
        {resource !== 'reservations' && <button className="text-link" disabled={busy} onClick={() => { setEditing(item); setFailure(''); }}>Modifier</button>}
        <button className="text-link danger-link" disabled={busy} onClick={() => remove(item.id)}>Supprimer</button>
      </article>)}
      {data?.length === 0 && <p className="state-message">Aucun élément.</p>}
    </div>
    {editing && <div className="admin-editor"><form onSubmit={save}>
      <h2>{editing === 'new' ? 'Ajouter' : 'Modifier'} · {resource}</h2>
      {fields[resource].map(name => {
        const value = editing === 'new' ? '' : String(editing[name] ?? '');
        const type = fieldType(name);
        return <label key={name}>{labels[name]}
          {name === 'description' ? <textarea name={name} defaultValue={value} /> :
            <input name={name} type={type} defaultValue={value} required={name !== 'adresse'}
              pattern={type === 'text' ? '.*\\S.*' : undefined} maxLength={lengths[name]}
              min={name === 'prix' ? 0 : type === 'number' ? 1 : undefined}
              max={name === 'prix' ? 999999.99 : undefined} step={name === 'prix' ? '0.01' : type === 'datetime-local' ? 1 : undefined} />}
        </label>;
      })}
      {failure && <p className="form-error" role="alert">{failure}</p>}
      <div className="hero-actions">
        <button className="button button-primary" disabled={busy}>{busy ? 'Enregistrement…' : 'Enregistrer'}</button>
        <button type="button" className="button button-secondary" disabled={busy} onClick={() => { setEditing(null); setFailure(''); }}>Fermer</button>
      </div>
    </form></div>}
  </>;
}

export function AdminPage() {
  const [resource, setResource] = useState<Resource>('films');
  return <section className="page-intro section-wrap admin-page">
    <h1>Administration</h1><p>Gérez le catalogue, les séances, les comptes et les réservations.</p>
    <div className="admin-tabs">{(Object.keys(fields) as Resource[]).map(item =>
      <button key={item} className={resource === item ? 'active' : ''} onClick={() => setResource(item)}>{item}</button>)}
    </div>
    <AdminTable key={resource} resource={resource} />
  </section>;
}
