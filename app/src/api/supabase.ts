import { createClient } from '@supabase/supabase-js';

export const SUPABASE_URL = (import.meta.env.VITE_SUPABASE_URL as string | undefined) ?? '';
export const SUPABASE_KEY = (import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined) ?? '';
export const cloudConfigured = !!SUPABASE_URL && !!SUPABASE_KEY;
const REMEMBER_KEY = 'mbot.remember';

/** "Remember this device" = session in localStorage; otherwise sessionStorage (gone when the tab/app closes). */
export const rememberDevice = () => localStorage.getItem(REMEMBER_KEY) !== '0';
export function setRememberFlag(v: boolean) {
  localStorage.setItem(REMEMBER_KEY, v ? '1' : '0');
  // move existing session between stores
  const [from, to] = v ? [sessionStorage, localStorage] : [localStorage, sessionStorage];
  for (let i = from.length - 1; i >= 0; i--) { const k = from.key(i)!; if (k.startsWith('sb-')) { to.setItem(k, from.getItem(k)!); from.removeItem(k); } }
}
const storage = {
  getItem: (k: string) => localStorage.getItem(k) ?? sessionStorage.getItem(k),
  setItem: (k: string, v: string) => { const [a, b] = rememberDevice() ? [localStorage, sessionStorage] : [sessionStorage, localStorage]; a.setItem(k, v); b.removeItem(k); },
  removeItem: (k: string) => { localStorage.removeItem(k); sessionStorage.removeItem(k); },
};

export const supabase = cloudConfigured
  ? createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { storage, persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } })
  : (null as never);
