import { handler, ownChild, requireAdult } from '../_shared/common.ts';
// POST { child_id }  -> deletes auth user; FK cascades remove profile, progress, completions, unlocks, log, programs, sessions.
Deno.serve(handler(async (req, body) => {
  const { user, db } = await requireAdult(req);
  const child = await ownChild(db, user.id, body.child_id);
  const { error } = await db.auth.admin.deleteUser(child.id);
  if (error) throw new Error(error.message);
  return { ok: true };
}));
