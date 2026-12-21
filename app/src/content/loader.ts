import sample from './sample-curriculum.json';
import { validateCurriculum } from './validate';
import type { Activity, Curriculum, Level } from './types';

let cached: Curriculum | null = null;

/** Loads /curriculum.json (copied from content/ at build time; replace the file to ship new content, no code changes).
 *  Falls back to the bundled sample if the file is absent or invalid. */
export async function loadCurriculum(): Promise<Curriculum> {
  if (cached) return cached;
  try {
    const res = await fetch(`${import.meta.env.BASE_URL}curriculum.json`, { cache: 'no-cache' });
    const ct = res.headers.get('content-type') ?? '';
    if (!res.ok || !ct.includes('json')) throw new Error(`HTTP ${res.status} ${ct}`);
    cached = validateCurriculum(await res.json());
  } catch (e) {
    console.warn('[content] using bundled sample curriculum:', (e as Error).message);
    cached = validateCurriculum(sample);
  }
  return cached;
}
export const activitiesOf = (c: Curriculum, level: Level): Activity[] =>
  c.activities.filter((a) => a.level === level.id).sort((a, b) => a.order - b.order);
