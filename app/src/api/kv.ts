import { Capacitor } from '@capacitor/core';
import { Preferences } from '@capacitor/preferences';
export interface KV { get(k: string): Promise<string | null>; set(k: string, v: string): Promise<void>; remove(k: string): Promise<void> }
/** Capacitor Preferences on native (survives WebView storage eviction), localStorage on the web. */
export const defaultKV: KV = {
  async get(k) { return Capacitor.isNativePlatform() ? (await Preferences.get({ key: k })).value : localStorage.getItem(k); },
  async set(k, v) { if (Capacitor.isNativePlatform()) await Preferences.set({ key: k, value: v }); else localStorage.setItem(k, v); },
  async remove(k) { if (Capacitor.isNativePlatform()) await Preferences.remove({ key: k }); else localStorage.removeItem(k); },
};
export const memoryKV = (): KV => { const m = new Map<string, string>(); return { get: async (k) => m.get(k) ?? null, set: async (k, v) => { m.set(k, v); }, remove: async (k) => { m.delete(k); } }; };
