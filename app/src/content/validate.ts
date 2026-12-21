import type { Curriculum } from './types';

const TYPES = ['lesson', 'challenge', 'quiz', 'program'];
const STEPS = ['text', 'image', 'quiz', 'drive', 'program', 'sensor'];

/** Validates + normalises raw JSON. Throws Error with all problems listed. */
export function validateCurriculum(raw: any): Curriculum {
  const errs: string[] = [];
  if (!raw || typeof raw !== 'object') throw new Error('curriculum is not an object');
  const levels = Array.isArray(raw.levels) ? raw.levels : (errs.push('levels missing'), []);
  const acts = Array.isArray(raw.activities) ? raw.activities : (errs.push('activities missing'), []);
  const achs = Array.isArray(raw.achievements) ? raw.achievements : [];
  const lvIds = new Set<string>();
  for (const l of levels) {
    if (!l.id || typeof l.order !== 'number' || !l.title) errs.push(`bad level ${JSON.stringify(l).slice(0, 60)}`);
    if (lvIds.has(l.id)) errs.push(`duplicate level ${l.id}`);
    lvIds.add(l.id);
  }
  const ids = new Set<string>(acts.map((a: any) => a.id));
  if (ids.size !== acts.length) errs.push('duplicate activity ids');
  for (const a of acts) {
    if (!a.id || !a.title) errs.push('activity without id/title');
    if (!lvIds.has(a.level)) errs.push(`${a.id}: unknown level ${a.level}`);
    if (!TYPES.includes(a.type)) errs.push(`${a.id}: bad type ${a.type}`);
    if (typeof a.xp !== 'number') errs.push(`${a.id}: xp must be a number`);
    for (const r of a.requires ?? []) if (!ids.has(r)) errs.push(`${a.id}: unknown requires ${r}`);
    if (!Array.isArray(a.steps) || a.steps.length === 0) errs.push(`${a.id}: no steps`);
    for (const s of a.steps ?? []) if (!STEPS.includes(s.kind)) errs.push(`${a.id}: unknown step kind ${s.kind}`);
    if (!a.completion?.kind) errs.push(`${a.id}: completion.kind missing`);
  }
  if (errs.length) throw new Error('Invalid curriculum:\n' + errs.join('\n'));
  return {
    version: raw.version ?? 1,
    levels: [...levels].sort((a, b) => a.order - b.order),
    activities: acts.map((a: any) => ({ ...a, requires: a.requires ?? [] })),
    achievements: achs,
  };
}
