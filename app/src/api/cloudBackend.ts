import type { Curriculum } from '../content/types';
import { applyCompletion, RuleError, type ChildState, type CompleteResult } from './levels';
import { defaultKV, type KV } from './kv';
import { newEventId, OfflineQueue } from './offlineQueue';
import { setRememberFlag, supabase } from './supabase';
import { ApiError, type Backend, type MyState, type SavedProgram, type SessionInfo } from './types';

export const CHILD_DOMAIN = 'kids.m-bot.invalid';
export const childLogin = (username: string, familyCode: string) => `${username.trim().toLowerCase()}.${familyCode.trim().toLowerCase()}@${CHILD_DOMAIN}`;
/** Must match supabase/functions/_shared/common.ts pinToPassword */
export const pinPassword = (pin: string, familyCode: string) => `${familyCode.trim().toLowerCase()}-${pin}`;

const isNetwork = (e: any) => !e?.code && /fetch|network|load failed|timeout/i.test(String(e?.message ?? e)) || (typeof navigator !== 'undefined' && navigator.onLine === false);
const wrap = (e: any): ApiError => new ApiError(e?.message ?? String(e), e?.code, isNetwork(e));

export class CloudBackend implements Backend {
  readonly mode = 'cloud' as const;
  private queue: OfflineQueue;
  private cache: MyState | null = null;
  constructor(private cur: Curriculum, private kv: KV = defaultKV) {
    this.queue = new OfflineQueue(kv, 'mbot.queue.v1');
    if (typeof window !== 'undefined') window.addEventListener('online', () => void this.syncNow());
  }
  async getSession(): Promise<SessionInfo | null> {
    const { data } = await supabase.auth.getSession();
    const u = data.session?.user; if (!u) return null;
    return { role: u.app_metadata?.role === 'child' ? 'child' : 'adult', userId: u.id, email: u.email ?? undefined };
  }
  onAuthChange(cb: (e: 'SIGNED_OUT' | 'PASSWORD_RECOVERY' | 'SIGNED_IN') => void) {
    const { data } = supabase.auth.onAuthStateChange((ev: string) => {
      if (ev === 'SIGNED_OUT' || ev === 'PASSWORD_RECOVERY' || ev === 'SIGNED_IN') cb(ev);
    });
    return () => data.subscription.unsubscribe();
  }
  async adultSignUp(a: Parameters<Backend['adultSignUp']>[0]) {
    const { data, error } = await supabase.auth.signUp({ email: a.email, password: a.password,
      options: { emailRedirectTo: location.origin + '/', data: { account_type: a.accountType, display_name: a.displayName, consent_version: a.consentVersion } } });
    if (error) throw wrap(error);
    return { needsEmailConfirmation: !data.session };
  }
  async adultSignIn(email: string, password: string, remember: boolean) {
    setRememberFlag(remember);
    const { error } = await supabase.auth.signInWithPassword({ email, password }); if (error) throw wrap(error);
  }
  async childSignIn(code: string, username: string, pin: string, remember: boolean) {
    setRememberFlag(remember);
    const { error } = await supabase.auth.signInWithPassword({ email: childLogin(username, code), password: pinPassword(pin, code) });
    if (error) throw new ApiError(isNetwork(error) ? 'No internet connection' : 'Wrong family code, name or PIN', error.code, isNetwork(error));
  }
  async signOut(everywhere = false) {
    await supabase.auth.signOut({ scope: everywhere ? 'global' : 'local' }).catch(() => {});
    this.cache = null; await this.kv.remove('mbot.cache.state');
  }
  async requestPasswordReset(email: string) {
    const { error } = await supabase.auth.resetPasswordForEmail(email, { redirectTo: location.origin + '/reset-password' }); if (error) throw wrap(error);
  }
  async updatePassword(password: string) { const { error } = await supabase.auth.updateUser({ password }); if (error) throw wrap(error); }
  async setRemember(v: boolean) { setRememberFlag(v); }

  async getMyState(): Promise<MyState> {
    await this.syncNow();
    const { data, error } = await supabase.rpc('get_my_state');
    if (error) {
      if (isNetwork(error)) {
        const cached = this.cache ?? JSON.parse((await this.kv.get('mbot.cache.state')) ?? 'null');
        if (cached) return cached;
      }
      throw wrap(error);
    }
    this.cache = data as MyState; await this.kv.set('mbot.cache.state', JSON.stringify(data));
    return this.cache;
  }
  private async setCache(s: ChildState) {
    if (this.cache && this.cache.role === 'child') { this.cache = { ...s, role: 'child', family_code: this.cache.family_code } as MyState; await this.kv.set('mbot.cache.state', JSON.stringify(this.cache)); }
  }
  async completeActivity(activityId: string, score: number, robotId?: string | null): Promise<CompleteResult> {
    const eventId = newEventId();
    await this.syncNow(); // keep ordering: earlier offline completions first
    if ((await this.queue.size()) === 0) {
      const { data, error } = await supabase.rpc('complete_activity', { p_activity_id: activityId, p_client_event_id: eventId, p_score: score, p_robot_id: robotId ?? null });
      if (!error) { if (this.cache?.role === 'child') void this.getMyState().catch(() => {}); return data as CompleteResult; }
      if (!isNetwork(error)) throw wrap(error);
    }
    // offline: queue + optimistic local result
    await this.queue.enqueue({ type: 'complete', clientEventId: eventId, activityId, score, robotId: robotId ?? null, at: new Date().toISOString() });
    const base = (this.cache?.role === 'child' ? this.cache : null) ?? JSON.parse((await this.kv.get('mbot.cache.state')) ?? 'null');
    if (!base) throw new ApiError('Offline and no saved progress yet', undefined, true);
    try {
      const { state, result } = applyCompletion(this.cur, base, activityId, score);
      this.cache = base; await this.setCache(state); return { ...result, offline: true };
    } catch (e) { if (e instanceof RuleError) throw new ApiError(e.message, 'P0001'); throw e; }
  }
  async pendingSync() { return this.queue.size(); }
  async syncNow() {
    if ((await this.queue.size()) === 0) return;
    await this.queue.flush(async (it) => {
      const { error } = await supabase.rpc('complete_activity', { p_activity_id: it.activityId, p_client_event_id: it.clientEventId, p_score: it.score, p_robot_id: it.robotId ?? null });
      if (!error) return 'ok';
      if (isNetwork(error)) return 'retry';
      if (error.code === '28000' || error.code === 'PGRST301' || error.code === '42501') return 'retry'; // not signed in (yet): keep for later
      console.warn('[sync] dropping rejected completion', it.activityId, error.message); return 'drop';
    });
  }
  async updateSettings(patch: Record<string, unknown>) { const { error } = await supabase.rpc('update_settings', { p_settings: patch }); if (error) throw wrap(error); }
  savePrograms = {
    save: async (name: string, workspace: unknown, activityId?: string | null, id?: string | null) => {
      const { data, error } = await supabase.rpc('save_program', { p_name: name, p_workspace: workspace, p_activity_id: activityId ?? null, p_id: id ?? null });
      if (error) throw wrap(error); return data as string;
    },
    list: async (): Promise<SavedProgram[]> => {
      const { data, error } = await supabase.from('saved_programs').select('id,name,activity_id,workspace,updated_at').order('updated_at', { ascending: false });
      if (error) throw wrap(error); return data as SavedProgram[];
    },
    remove: async (id: string) => { const { error } = await supabase.from('saved_programs').delete().eq('id', id); if (error) throw wrap(error); },
  };
  private async fn<T>(name: string, body: unknown): Promise<T> {
    const { data, error } = await supabase.functions.invoke(name, { body: body as Record<string, unknown> });
    if (error) {
      let msg = error.message; try { msg = (await (error as any).context?.json?.())?.error ?? msg; } catch { /* keep */ }
      throw new ApiError(msg, undefined, isNetwork(error));
    }
    return data as T;
  }
  async createChild(username: string, pin: string, avatar: string) { await this.fn('create-child', { username, pin, avatar }); }
  async resetPin(childId: string, pin: string) { await this.fn('reset-child-pin', { child_id: childId, pin }); }
  async deleteChild(childId: string) { await this.fn('delete-child', { child_id: childId }); }
  async exportData() { return this.fn('export-data', {}); }
  async deleteAccount() { await this.fn('delete-account', { confirm: 'DELETE' }); await this.signOut(); }
  async startRobotSession(hwid: string, fw?: string) {
    const { data, error } = await supabase.rpc('start_robot_session', { p_hardware_id: hwid, p_fw_version: fw ?? null });
    if (error) return null; // robot session logging is best-effort
    return { sessionId: data.session_id as string, robotId: data.robot_id as string };
  }
  async endRobotSession(id: string) { await supabase.rpc('end_robot_session', { p_session_id: id }); }
}
