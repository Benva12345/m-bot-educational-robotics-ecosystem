import { admin, checkPin, childEmail, handler, HttpError, pinToPassword, requireAdult, USERNAME_RE } from '../_shared/common.ts';

const MAX_CHILDREN = 10;
// POST { username, pin, avatar? }  (Authorization: Bearer <adult access token>)
Deno.serve(handler(async (req, body) => {
  const { user, db } = await requireAdult(req);
  const username = String(body.username ?? '').toLowerCase();
  if (!USERNAME_RE.test(username)) throw new HttpError(400, 'username: 3-16 letters/digits');
  const pin = checkPin(body.pin);
  const avatar = typeof body.avatar === 'string' ? body.avatar.slice(0, 40) : 'robot';
  const { data: adult } = await db.from('adults').select('family_code').eq('id', user.id).single();
  const { count } = await db.from('children').select('id', { count: 'exact', head: true }).eq('guardian_id', user.id);
  if ((count ?? 0) >= MAX_CHILDREN) throw new HttpError(409, 'child limit reached');
  const { data: dupe } = await db.from('children').select('id').eq('guardian_id', user.id).eq('username', username).maybeSingle();
  if (dupe) throw new HttpError(409, 'username already used in this family');
  const { data, error } = await admin().auth.admin.createUser({
    email: childEmail(username, adult!.family_code),
    password: pinToPassword(pin, adult!.family_code),
    email_confirm: true,
    app_metadata: { role: 'child', guardian_id: user.id, username, avatar }, // read by the handle_new_user trigger
  });
  if (error) throw new HttpError(400, error.message);
  return { child: { id: data.user!.id, username, avatar }, family_code: adult!.family_code };
}));
