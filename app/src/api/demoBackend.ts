import type { Curriculum } from '../content/types';
import { applyCompletion, newChildState, RuleError, type ChildState, type CompleteResult } from './levels';
import { defaultKV, type KV } from './kv';
import { newEventId } from './offlineQueue';
import { ApiError, type AdultState, type Backend, type MyState, type SavedProgram, type SessionInfo } from './types';

interface DemoDB { children: ChildState[]; programs: Record<string, SavedProgram[]>; activeChild: string | null; adult: boolean; events: string[] }
const KEY = 'mbot.demo.v1';

/** Local-only backend so the app can be tried with no server. One demo child ("demo"), one demo adult. */
export class DemoBackend implements Backend {
  readonly mode = 'demo' as const;
  private db: DemoDB | null = null;
  private cbs = new Set<(e: 'SIGNED_OUT' | 'PASSWORD_RECOVERY' | 'SIGNED_IN') => void>();
  constructor(private cur: Curriculum, private kv: KV = defaultKV) {}
  private async load(): Promise<DemoDB> {
    if (this.db) return this.db;
    try { this.db = JSON.parse((await this.kv.get(KEY)) ?? 'null'); } catch { this.db = null; }
    if (!this.db) this.db = { children: [newChildState(this.cur, 'demo-child', 'explorer')], programs: {}, activeChild: null, adult: false, events: [] };
    return this.db!;
  }
  private async save() { await this.kv.set(KEY, JSON.stringify(this.db)); }
  async getSession(): Promise<SessionInfo | null> {
    const d = await this.load();
    return d.activeChild ? { role: 'child', userId: d.activeChild } : d.adult ? { role: 'adult', userId: 'demo-adult', email: 'demo@example.com' } : null;
  }
  onAuthChange(cb: (e: 'SIGNED_OUT' | 'PASSWORD_RECOVERY' | 'SIGNED_IN') => void) { this.cbs.add(cb); return () => { this.cbs.delete(cb); }; }
  async adultSignUp() { const d = await this.load(); d.adult = true; d.activeChild = null; await this.save(); this.cbs.forEach((f) => f('SIGNED_IN')); return { needsEmailConfirmation: false }; }
  async adultSignIn() { const d = await this.load(); d.adult = true; d.activeChild = null; await this.save(); this.cbs.forEach((f) => f('SIGNED_IN')); }
  async childSignIn(_code: string, username: string) {
    const d = await this.load(); const c = d.children.find((x) => x.username === username.toLowerCase());
    if (!c) throw new ApiError('Wrong name or PIN');
    d.activeChild = c.id; d.adult = false; await this.save(); this.cbs.forEach((f) => f('SIGNED_IN'));
  }
  async signOut() { const d = await this.load(); d.activeChild = null; d.adult = false; await this.save(); this.cbs.forEach((f) => f('SIGNED_OUT')); }
  async requestPasswordReset() {}
  async updatePassword() {}
  async setRemember() {}
  private async child(): Promise<ChildState> {
    const d = await this.load(); const c = d.children.find((x) => x.id === d.activeChild);
    if (!c) throw new ApiError('not signed in as a child'); return c;
  }
  async getMyState(): Promise<MyState> {
    const d = await this.load();
    if (d.activeChild) return { ...(await this.child()), role: 'child', family_code: 'DEMO42' };
    const a: AdultState = { role: 'adult', id: 'demo-adult', account_type: 'parent', display_name: 'Demo parent', family_code: 'DEMO42',
      consent_version: 'demo', consent_at: new Date().toISOString(), children: d.children };
    return a;
  }
  async completeActivity(activityId: string, score: number): Promise<CompleteResult> {
    const d = await this.load(); const c = await this.child();
    try {
      const { state, result } = applyCompletion(this.cur, c, activityId, score);
      d.children = d.children.map((x) => (x.id === c.id ? state : x)); await this.save(); return result;
    } catch (e) { if (e instanceof RuleError) throw new ApiError(e.message, 'P0001'); throw e; }
  }
  async pendingSync() { return 0; }
  async syncNow() {}
  async updateSettings(patch: Record<string, unknown>) {
    const d = await this.load(); const c = await this.child(); c.settings = { ...c.settings, ...patch }; await this.save();
  }
  savePrograms = {
    save: async (name: string, workspace: unknown, activityId?: string | null, id?: string | null) => {
      const d = await this.load(); const c = await this.child(); const list = (d.programs[c.id] ??= []);
      const pid = id && list.some((p) => p.id === id) ? id : newEventId();
      const rec: SavedProgram = { id: pid, name, workspace, activity_id: activityId, updated_at: new Date().toISOString() };
      d.programs[c.id] = [rec, ...list.filter((p) => p.id !== pid)].slice(0, 50); await this.save(); return pid;
    },
    list: async () => { const d = await this.load(); const c = await this.child(); return d.programs[c.id] ?? []; },
    remove: async (id: string) => { const d = await this.load(); const c = await this.child(); d.programs[c.id] = (d.programs[c.id] ?? []).filter((p) => p.id !== id); await this.save(); },
  };
  async createChild(username: string, _pin: string, avatar: string) {
    const d = await this.load();
    if (d.children.some((c) => c.username === username)) throw new ApiError('username already used');
    d.children.push(newChildState(this.cur, newEventId(), username, avatar)); await this.save();
  }
  async resetPin() {}
  async deleteChild(id: string) { const d = await this.load(); d.children = d.children.filter((c) => c.id !== id); delete d.programs[id]; await this.save(); }
  async exportData() { return await this.load(); }
  async deleteAccount() { await this.kv.remove(KEY); this.db = null; this.cbs.forEach((f) => f('SIGNED_OUT')); }
  async startRobotSession() { return null; }
  async endRobotSession() {}
}
