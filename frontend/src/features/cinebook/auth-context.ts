import { createContext } from 'react';
import type { CineUser } from './api';

export type AuthState = {
  user: CineUser | null;
  ready: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  updateAccount: (name: string, email: string) => Promise<void>;
  deleteAccount: () => Promise<void>;
};

export const AuthContext = createContext<AuthState | null>(null);
