import { checkPin, handler, ownChild, pinToPassword, requireAdult } from '../_shared/common.ts';
// POST { child_id, pin }
Deno.serve(handler(async (req, body) => {
  const { user, db } = await requireAdult(req);
  const child = await ownChild(db, user.id, body.child_id);
  const pin = checkPin(body.pin);
  const { data: adult } = await db.from('adults').select('family_code').eq('id', user.id).single();
  const { error } = await db.auth.admin.updateUserById(child.id, { password: pinToPassword(pin, adult!.family_code) });
  if (error) throw new Error(error.message);
  return { ok: true };
}));
