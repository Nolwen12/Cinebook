import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { api, apiConfigured, saveToken, storedToken, type CineUser } from './api';
import { AuthContext, type AuthState } from './auth-context';

export function AuthProvider({ children }: { children: ReactNode }) {
  const [hasBackendToken] = useState(() => apiConfigured && Boolean(storedToken()));
  const [user, setUser] = useState<CineUser | null>(() => {
    if (apiConfigured) return null;
    try { return JSON.parse(localStorage.getItem('cinebook.demo.user') ?? 'null') as CineUser | null; }
    catch { localStorage.removeItem('cinebook.demo.user'); return null; }
  });
  const [ready, setReady] = useState(!hasBackendToken);

  useEffect(() => {
    if (!hasBackendToken) return;
    let active = true;
    api.me().then(account => { if (active) setUser(account); }).catch(() => { if (active) { saveToken(null); setUser(null); } }).finally(() => { if (active) setReady(true); });
    return () => { active = false; };
  }, [hasBackendToken]);

  const value = useMemo<AuthState>(() => ({
    user, ready,
    async login(email, password) {
      if (apiConfigured) {
        const account = await api.login(email, password);
        setUser(account);
        return;
      }
      const demoUser = { id: 'demo-user', name: 'Compte démo', email, role: 'user' as const };
      localStorage.setItem('cinebook.demo.user', JSON.stringify(demoUser));
      setUser(demoUser);
    },
    async register(name, email, password) {
      if (!apiConfigured) throw new Error('L’inscription sera disponible quand le backend sera connecté.');
      await api.register({ name, email, password });
    },
    logout() { saveToken(null); localStorage.removeItem('cinebook.demo.user'); setUser(null); },
    async updateAccount(name, email) {
      if (apiConfigured) await api.updateMe({ name, email });
      if (user) {
        const account = { ...user, name: name.trim(), email };
        if (!apiConfigured) localStorage.setItem('cinebook.demo.user', JSON.stringify(account));
        setUser(account);
      }
    },
    async deleteAccount() {
      if (apiConfigured) await api.deleteMe();
      saveToken(null); localStorage.removeItem('cinebook.demo.user'); setUser(null);
    },
  }), [user, ready]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
