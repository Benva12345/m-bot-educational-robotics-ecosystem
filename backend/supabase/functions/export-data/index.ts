import { handler, requireAdult } from '../_shared/common.ts';
// POST {}  -> GDPR Art. 15/20 export (JSON) of the adult's data and everything about their children.
Deno.serve(handler(async (req) => {
  const { user, db } = await requireAdult(req);
  const [adult, children, robots] = await Promise.all([
    db.from('adults').select('*').eq('id', user.id).single(),
    db.from('children').select('*').eq('guardian_id', user.id),
    db.from('robots').select('*').eq('owner_adult_id', user.id),
  ]);
  const ids = (children.data ?? []).map((c: any) => c.id);
  const byChild = async (table: string) => ids.length ? (await db.from(table).select('*').in('child_id', ids)).data ?? [] : [];
  return {
    exported_at: new Date().toISOString(),
    account: { email: user.email, ...adult.data },
    children: children.data ?? [],
    child_progress: await byChild('child_progress'),
    activity_completions: await byChild('activity_completions'),
    achievement_unlocks: await byChild('achievement_unlocks'),
    activity_log: await byChild('activity_log'),
    saved_programs: await byChild('saved_programs'),
    robot_sessions: await byChild('robot_sessions'),
    robots: robots.data ?? [],
  };
}));
