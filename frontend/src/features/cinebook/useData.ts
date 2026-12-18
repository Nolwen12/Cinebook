import { useEffect, useState } from 'react';

export function useData<T>(load: () => Promise<T>) {
  const [data, setData] = useState<T>();
  const [error, setError] = useState('');
  const [version, setVersion] = useState(0);
  useEffect(() => {
    let active = true;
    load().then(result => {
      if (active) { setData(result); setError(''); }
    }).catch(reason => {
      if (active) setError(reason instanceof Error ? reason.message : 'Chargement impossible.');
    });
    return () => { active = false; };
  }, [load, version]);
  return { data, error, refresh: () => setVersion(v => v + 1) };
}
