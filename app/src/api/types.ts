import type { ChildState, CompleteResult } from './levels';

export type Role = 'adult' | 'child';
export interface SessionInfo { role: Role; userId: string; email?: string }
export interface AdultState {
  role: 'adult'; id: string; account_type: 'parent' | 'teacher'; display_name?: string | null; family_code: string;
  consent_version: string; consent_at: string; children: ChildState[];
}
export type ChildMyState = ChildState & { role: 'child' };
export type MyState = AdultState | ChildMyState;
export interface SavedProgram { id: string; name: string; activity_id?: string | null; workspace: unknown; updated_at: string }

export class ApiError extends Error { constructor(message: string, public code?: string, public network = false) { super(message); } }

/** Everything the UI needs from a backend. Implemented by DemoBackend (local) and CloudBackend (Supabase). */
export interface Backend {
  readonly mode: 'demo' | 'cloud';
  getSession(): Promise<SessionInfo | null>;
  onAuthChange(cb: (event: 'SIGNED_OUT' | 'PASSWORD_RECOVERY' | 'SIGNED_IN') => void): () => void;
  adultSignUp(a: { email: string; password: string; accountType: 'parent' | 'teacher'; displayName?: string; consentVersion: string }): Promise<{ needsEmailConfirmation: boolean }>;
  adultSignIn(email: string, password: string, remember: boolean): Promise<void>;
  childSignIn(familyCode: string, username: string, pin: string, remember: boolean): Promise<void>;
  signOut(everywhere?: boolean): Promise<void>;
  requestPasswordReset(email: string): Promise<void>;
  updatePassword(password: string): Promise<void>;
  setRemember(remember: boolean): Promise<void>;
  getMyState(): Promise<MyState>;
  completeActivity(activityId: string, score: number, robotId?: string | null): Promise<CompleteResult>;
  pendingSync(): Promise<number>;
  syncNow(): Promise<void>;
  updateSettings(patch: Record<string, unknown>): Promise<void>;
  savePrograms: { save(name: string, workspace: unknown, activityId?: string | null, id?: string | null): Promise<string>; list(): Promise<SavedProgram[]>; remove(id: string): Promise<void> };
  createChild(username: string, pin: string, avatar: string): Promise<void>;
  resetPin(childId: string, pin: string): Promise<void>;
  deleteChild(childId: string): Promise<void>;
  exportData(): Promise<unknown>;
  deleteAccount(): Promise<void>;
  startRobotSession(hwid: string, fw?: string): Promise<{ sessionId: string; robotId: string } | null>;
  endRobotSession(sessionId: string): Promise<void>;
}
