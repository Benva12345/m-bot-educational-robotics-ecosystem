// Client-side mirror of the server rules (complete_activity / compute_level / achievement_met in backend/supabase/migrations).
// Used by demo mode and for optimistic offline updates. The server stays authoritative.
import type { Achievement, Activity, Curriculum } from '../content/types';

export interface Completion { activity_id: string; stars: number; completed_at: string }
export interface ChildState {
  id: string; username: string; avatar: string; xp: number; level: number; level_id: string | null;
  current_activity_id: string | null; completions: Completion[]; achievements: { id: string; unlocked_at: string }[];
  settings: Record<string, any>; family_code?: string; last_activity_at?: string | null;
}
export interface CompleteResult {
  duplicate: boolean; xp_awarded: number; stars?: number; xp: number; level: number; level_id: string | null; leveled_up: boolean;
  new_achievements: { id: string; title: string; icon?: string }[]; next_activity_id: string | null; offline?: boolean;
}

const doneSet = (s: ChildState) => new Set(s.completions.map((c) => c.activity_id));

export function levelComplete(c: Curriculum, levelId: string, done: Set<string>): boolean {
  const acts = c.activities.filter((a) => a.level === levelId);
  const finals = acts.filter((a) => a.final);
  return (finals.length ? finals : acts).every((a) => done.has(a.id));
}
/** highest consecutively-unlocked level: xp >= xpToUnlock AND previous level complete */
export function computeLevel(c: Curriculum, xp: number, done: Set<string>): { ord: number; id: string } {
  const lv = c.levels.filter((l) => !l.optional).sort((a, b) => a.order - b.order);
  let cur = { ord: lv[0].order, id: lv[0].id };
  for (let i = 1; i < lv.length; i++) {
    if (xp >= lv[i].xpToUnlock && levelComplete(c, lv[i - 1].id, done)) cur = { ord: lv[i].order, id: lv[i].id }; else break;
  }
  return cur;
}
/** optional levels: xpToUnlock only (activity prerequisites are checked separately); core levels: child's level number */
export function levelUnlocked(c: Curriculum, s: { level: number; xp: number }, levelId: string): boolean {
  const l = c.levels.find((x) => x.id === levelId);
  return !!l && (l.optional ? s.xp >= l.xpToUnlock : l.order <= s.level);
}
export function nextActivity(c: Curriculum, levelOrd: number, done: Set<string>): string | null {
  const ord = new Map(c.levels.filter((l) => !l.optional).map((l) => [l.id, l.order]));
  const cand = c.activities.filter((a) => (ord.get(a.level) ?? 99) <= levelOrd && !done.has(a.id) && a.requires.every((r) => done.has(r)))
    .sort((a, b) => (ord.get(a.level)! - ord.get(b.level)!) || a.order - b.order);
  return cand[0]?.id ?? null;
}
export function achievementMet(c: Curriculum, s: ChildState, a: Achievement, done: Set<string>): boolean {
  const r: any = a.rule;
  switch (r.kind) {
    case 'activity': return done.has(r.activity ?? r.activityId ?? r.id);
    case 'xp': return s.xp >= (r.min ?? r.xp ?? Infinity);
    case 'level': return levelComplete(c, r.level, done);
    case 'count': {
      const n = c.activities.filter((x) => done.has(x.id) && (!r.activityType || x.type === r.activityType)
        && (!r.completionKind || x.completion.kind === r.completionKind) && (!r.level || x.level === r.level)).length;
      return n >= (r.min ?? Infinity);
    }
  }
  return false;
}
export const starsFor = (score: number) => (score >= 90 ? 3 : score >= 60 ? 2 : 1);

export class RuleError extends Error {}

/** Pure: applies a completion. Throws RuleError when the server would reject it. */
export function applyCompletion(c: Curriculum, s: ChildState, activityId: string, score = 100, now = new Date().toISOString()): { state: ChildState; result: CompleteResult } {
  const act: Activity | undefined = c.activities.find((a) => a.id === activityId);
  if (!act) throw new RuleError('unknown activity');
  const done = doneSet(s);
  if (!levelUnlocked(c, s, act.level)) throw new RuleError('level locked');
  const missing = act.requires.find((r) => !done.has(r));
  if (missing) throw new RuleError(`prerequisite not completed: ${missing}`);
  const sc = Math.max(0, Math.min(100, Math.round(score)));
  const stars = starsFor(sc);
  const first = !done.has(activityId);
  const xpAward = first ? act.xp : 0;
  const completions = [...s.completions.filter((x) => x.activity_id !== activityId),
    { activity_id: activityId, stars: Math.max(stars, s.completions.find((x) => x.activity_id === activityId)?.stars ?? 0), completed_at: s.completions.find((x) => x.activity_id === activityId)?.completed_at ?? now }];
  const done2 = new Set(completions.map((x) => x.activity_id));
  const xp = s.xp + xpAward;
  const lv = computeLevel(c, xp, done2);
  const level = Math.max(lv.ord, s.level); const level_id = lv.ord >= s.level ? lv.id : s.level_id;
  const st: ChildState = { ...s, xp, level, level_id, completions, last_activity_at: now, current_activity_id: nextActivity(c, level, done2) };
  const have = new Set(s.achievements.map((a) => a.id)); const fresh: CompleteResult['new_achievements'] = [];
  for (const a of c.achievements) if (!have.has(a.id) && achievementMet(c, st, a, done2)) {
    fresh.push({ id: a.id, title: a.title, icon: a.icon }); st.achievements = [...st.achievements, { id: a.id, unlocked_at: now }];
  }
  return { state: st, result: { duplicate: false, xp_awarded: xpAward, stars, xp, level, level_id, leveled_up: level > s.level, new_achievements: fresh, next_activity_id: st.current_activity_id } };
}
export const newChildState = (c: Curriculum, id: string, username: string, avatar = 'robot'): ChildState => {
  const done = new Set<string>();
  return { id, username, avatar, xp: 0, level: c.levels[0].order, level_id: c.levels[0].id, completions: [], achievements: [], settings: {},
    current_activity_id: nextActivity(c, c.levels[0].order, done) };
};
/** xp needed/progress inside the current level, for the XP bar */
export function xpBar(c: Curriculum, s: ChildState): { cur: number; next: number | null; pct: number } {
  const lv = c.levels.filter((l) => !l.optional).sort((a, b) => a.order - b.order);
  const nxt = lv.find((l) => l.order > s.level);
  const base = lv.find((l) => l.order === s.level)?.xpToUnlock ?? 0;
  if (!nxt) return { cur: s.xp, next: null, pct: 100 };
  return { cur: s.xp, next: nxt.xpToUnlock, pct: Math.max(0, Math.min(100, ((s.xp - base) / Math.max(1, nxt.xpToUnlock - base)) * 100)) };
}
