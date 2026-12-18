import { useCallback, useState, type FormEvent } from 'react';
import { api } from './api';
import { useAuth } from './useAuth';
import { useData } from './useData';

function Thread({ id, onCreate }: { id: string; onCreate: (id: string) => void }) {
  const { data, error, refresh } = useData(useCallback(() => id ? api.messages(id) : Promise.resolve([]), [id]));
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState('');
  async function send(event: FormEvent) {
    event.preventDefault();
    const content = draft.trim();
    if (!content || busy) return;
    setBusy(true); setFailure('');
    try {
      if (id) {
        await api.reply(id, content);
        refresh();
      } else {
        const message = await api.startConversation(content);
        onCreate(message.conversation_id);
      }
      setDraft('');
    } catch (reason) { setFailure(reason instanceof Error ? reason.message : 'Envoi impossible.'); }
    finally { setBusy(false); }
  }
  return <article className="cinema-detail thread">
    <div className="section-heading">
      <h2>{id ? `Discussion ${id.slice(0, 8)}` : 'Nouvelle discussion'}</h2>
      {id && <button className="text-link" onClick={refresh}>Actualiser</button>}
    </div>
    {error && <p className="form-error" role="alert">{error}</p>}
    {!data && !error && <p>Chargement…</p>}
    {data?.map(message => <div key={message.id_message}>
      <small>{message.sender === 'admin' ? 'Administration' : `Client #${message.id_utilisateur}`} · {new Date(message.created_at).toLocaleString('fr-FR')}</small>
      <p>{message.content}</p>
    </div>)}
    <form onSubmit={send}>
      <label>Votre message<textarea value={draft} onChange={event => setDraft(event.target.value)} disabled={busy} rows={4} required /></label>
      {failure && <p className="form-error" role="alert">{failure}</p>}
      <button className="button button-primary" disabled={busy || !draft.trim()}>{busy ? 'Envoi…' : 'Envoyer'}</button>
    </form>
  </article>;
}

export function Messages() {
  const { user } = useAuth();
  const { data, error, refresh } = useData(api.conversations);
  const [selected, setSelected] = useState<string>();
  const admin = user?.role === 'admin';
  const id = selected ?? data?.[0] ?? '';
  return <>
    <section className="page-intro section-wrap">
      <h1>Messagerie</h1>
      <button className="text-link" onClick={refresh}>Actualiser les discussions</button>
      {error && <p className="form-error" role="alert">{error}</p>}
    </section>
    <section className="section-wrap cinema-layout">
      <div className="cinema-list">
        {!admin && <button className="button button-primary" onClick={() => setSelected('')}>Nouvelle discussion</button>}
        {!data && !error && <p>Chargement…</p>}
        {data?.length === 0 && <p>Aucune discussion.</p>}
        {data?.map(key => <button key={key} className={id === key ? 'cinema-item active' : 'cinema-item'} onClick={() => setSelected(key)}>
          Discussion {key.slice(0, 8)}
        </button>)}
      </div>
      {(id || (!admin && (data || selected === ''))) && <Thread key={id} id={id} onCreate={key => { setSelected(key); refresh(); }} />}
    </section>
  </>;
}
