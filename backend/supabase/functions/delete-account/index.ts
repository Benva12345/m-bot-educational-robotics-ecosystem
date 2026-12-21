import { handler, HttpError, requireAdult } from '../_shared/common.ts';
// POST { confirm: "DELETE" }  -> GDPR erasure of the adult, all their children and all dependent data.
Deno.serve(handler(async (req, body) => {
  const { user, db } = await requireAdult(req);
  if (body.confirm !== 'DELETE') throw new HttpError(400, 'confirm must be "DELETE"');
  const { data: kids } = await db.from('children').select('id').eq('guardian_id', user.id);
  for (const k of kids ?? []) {
    const { error } = await db.auth.admin.deleteUser(k.id);
    if (error) throw new Error(error.message);
  }
  const { error } = await db.auth.admin.deleteUser(user.id);
  if (error) throw new Error(error.message);
  return { ok: true, deleted_children: kids?.length ?? 0 };
}));
