import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { validateCurriculum } from '../content/validate';
import { applyCompletion, computeLevel, newChildState, RuleError } from './levels';

const cur = validateCurriculum(JSON.parse(readFileSync(new URL('../../../content/curriculum.json', import.meta.url), 'utf8')));
const play = (ids: string[]) => {
  let s = newChildState(cur, 'c', 'kid'); let last: any;
  for (const id of ids) { const r = applyCompletion(cur, s, id, 100); s = r.state; last = r.result; }
  return { s, last };
};
describe('levels', () => {
  it('content loads: 5 levels', () => { expect(cur.levels.filter((l) => !l.optional)).toHaveLength(5); });
  it('enforces prerequisites and locked levels', () => {
    const s = newChildState(cur, 'c', 'kid');
    expect(() => applyCompletion(cur, s, 'L1-A2')).toThrow(RuleError);
    expect(() => applyCompletion(cur, s, 'L2-A1')).toThrow(RuleError);
    expect(() => applyCompletion(cur, s, 'nope')).toThrow(RuleError);
  });
  it('awards xp once, levels up after final challenge, unlocks achievements', () => {
    const { s, last } = play(['L1-A1', 'L1-A2', 'L1-A3', 'L1-A4', 'L1-A5']);
    expect(s.xp).toBe(130); expect(s.level).toBe(2); expect(last.leveled_up).toBe(true);
    expect(s.achievements.map((a) => a.id)).toEqual(expect.arrayContaining(['first-drive', 'connected', 'xp-100', 'level1-done']));
    expect(s.current_activity_id).toBe('L2-A1');
    const again = applyCompletion(cur, s, 'L1-A1', 100); expect(again.result.xp_awarded).toBe(0); expect(again.state.xp).toBe(130);
  });
  it('xp threshold alone does not unlock the next level', () => {
    const done = new Set(['L1-A1']); expect(computeLevel(cur, 9999, done).ord).toBe(1);
  });
  it('optional ARM track: opens after L4-A6, does not change the level or block L5', () => {
    const core = [...cur.activities].filter((a) => /^L[1-4]-/.test(a.level + '-')).sort((a, b) => a.level.localeCompare(b.level) || a.order - b.order).map((a) => a.id);
    expect(() => applyCompletion(cur, play(core.slice(0, -1)).s, 'ARM-A1')).toThrow(RuleError);
    let { s } = play(core); const level = s.level;
    for (const id of ['ARM-A1', 'ARM-A2', 'ARM-A3', 'ARM-A4', 'ARM-A5']) s = applyCompletion(cur, s, id).state;
    expect(s.level).toBe(level); expect(s.current_activity_id).toMatch(/^L5-/);
    expect(applyCompletion(cur, s, 'L5-A1').state.level).toBe(5);
  });
  it('count achievements', () => {
    const { s } = play(['L1-A1', 'L1-A2', 'L1-A3', 'L1-A4', 'L1-A5']);
    expect(s.achievements.some((a) => a.id === 'challenger')).toBe(true); // 3+ challenges
  });
});
