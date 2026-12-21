// Shared helpers for M-Bot edge functions (Deno). SUPABASE_URL / SUPABASE_ANON_KEY / SUPABASE_SERVICE_ROLE_KEY are injected by Supabase.
import { createClient, SupabaseClient, User } from 'npm:@supabase/supabase-js@2';

export const CHILD_DOMAIN = 'kids.m-bot.invalid';
const ALLOWED_ORIGINS = (Deno.env.get('ALLOWED_ORIGINS') ?? '*').split(',').map((s) => s.trim());

export function corsHeaders(req: Request): Record<string, string> {
  const origin = req.headers.get('origin') ?? '';
  const allow = ALLOWED_ORIGINS.includes('*') ? '*' : ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    Vary: 'Origin',
  };
}
export function json(req: Request, body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { ...corsHeaders(req), 'Content-Type': 'application/json' } });
}
export class HttpError extends Error {
  constructor(public status: number, message: string) { super(message); }
}
export const admin = (): SupabaseClient =>
  createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });

/** Verifies the caller's JWT and that they are an ADULT. Returns the user + admin client. */
export async function requireAdult(req: Request): Promise<{ user: User; db: SupabaseClient }> {
  const token = (req.headers.get('authorization') ?? '').replace(/^Bearer /i, '');
  if (!token) throw new HttpError(401, 'missing token');
  const db = admin();
  const { data, error } = await db.auth.getUser(token);
  if (error || !data.user) throw new HttpError(401, 'invalid token');
  const { data: adult } = await db.from('adults').select('id').eq('id', data.user.id).maybeSingle();
  if (!adult) throw new HttpError(403, 'adult account required');
  return { user: data.user, db };
}

/** Wraps a handler: CORS preflight, POST only, JSON body, error mapping. */
export function handler(fn: (req: Request, body: any) => Promise<unknown>) {
  return async (req: Request): Promise<Response> => {
    if (req.method === 'OPTIONS') return new Response('ok', { headers: corsHeaders(req) });
    try {
      if (req.method !== 'POST') throw new HttpError(405, 'POST only');
      const body = await req.json().catch(() => ({}));
      return json(req, await fn(req, body));
    } catch (e) {
      if (e instanceof HttpError) return json(req, { error: e.message }, e.status);
      console.error(e);
      return json(req, { error: 'internal error' }, 500);
    }
  };
}

export const USERNAME_RE = /^[a-z0-9]{3,16}$/;
export const PIN_RE = /^[0-9]{6}$/;
const WEAK_PINS = new Set(['000000', '111111', '123456', '654321', '123123', '112233', '121212']);
export function checkPin(pin: unknown): string {
  if (typeof pin !== 'string' || !PIN_RE.test(pin)) throw new HttpError(400, 'PIN must be 6 digits');
  if (WEAK_PINS.has(pin)) throw new HttpError(400, 'PIN too easy to guess');
  return pin;
}
/** The auth password is derived from the PIN so it satisfies min-length 8 without changing what the child types. */
export const pinToPassword = (pin: string, familyCode: string) => `${familyCode.toLowerCase()}-${pin}`;
export const childEmail = (username: string, familyCode: string) => `${username}.${familyCode.toLowerCase()}@${CHILD_DOMAIN}`;

export async function ownChild(db: SupabaseClient, adultId: string, childId: unknown) {
  if (typeof childId !== 'string') throw new HttpError(400, 'child_id required');
  const { data } = await db.from('children').select('id, username, guardian_id').eq('id', childId).eq('guardian_id', adultId).maybeSingle();
  if (!data) throw new HttpError(404, 'child not found');
  return data;
}
