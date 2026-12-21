# M-Bot backend (Supabase: Postgres + RLS + Auth + Edge Functions)

```
backend/
  supabase/migrations/   0001 schema + RLS, 0002 RPC functions + content import
  supabase/functions/    create-child, reset-child-pin, delete-child, delete-account, export-data (Deno/TS)
  supabase/config.toml   auth settings (reference for `supabase init` / dashboard)
  supabase/seed.sql      generated from content/curriculum.json
  seed/seed_content.mjs  generator: node seed/seed_content.mjs > supabase/seed.sql
  tests/                 auth stub + rls_test.sql + run.sh (local Postgres)
```

## Setup (step by step)
1. Create a project at supabase.com, **region: Central EU (Frankfurt)**. Plan: Free for development, **Pro (~$25/month) for production** (free projects pause after 1 week of inactivity). Sign the DPA (Dashboard → Legal).
2. Install the CLI (`npm i -g supabase` or brew) and from `backend/`:
   ```bash
   supabase login
   supabase link --project-ref <ref>
   supabase db push                       # applies migrations/
   node seed/seed_content.mjs > supabase/seed.sql
   psql "<connection string from Dashboard > Database>" -f supabase/seed.sql     # or paste seed.sql into the SQL editor
   supabase functions deploy create-child reset-child-pin delete-child delete-account export-data
   supabase secrets set ALLOWED_ORIGINS=https://your-app-domain        # CORS (default *)
   ```
   Re-run the seed whenever `content/curriculum.json` changes (idempotent upsert; removed items are deactivated, never deleted, so progress stays valid).
3. **Auth settings** (Dashboard → Authentication; mirrored in `config.toml`):
   - Providers → Email: enabled, **Confirm email = ON**, secure password change ON.
   - Password: minimum length **10**, require upper/lower/digits. (Child passwords are generated server-side as `<familycode>-<PIN>`, 13 chars, so they satisfy this.)
   - URL configuration: Site URL = your app URL; Redirect URLs: `https://<app>/reset-password`, `http://localhost:5173/reset-password`, `capacitor://localhost`, `https://localhost` (Android).
   - Rate limits: lower *sign-ups/sign-ins per IP* (e.g. 30 per 5 min) and email sends; enable CAPTCHA (hCaptcha/Turnstile) for sign-up if abused.
   - **Public child sign-ups are impossible by design**: any public sign-up becomes an *adult* (trigger `handle_new_user`); the role `child` can only be set through `app_metadata`, which only the service role (the `create-child` function) can write; the `@kids.m-bot.invalid` domain is rejected for public sign-ups. Keep "Allow new users to sign up" ON (adults need it) and never expose the service key.
   - Email templates: customise confirmation/reset text and sender (use custom SMTP for production).
4. App: set `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` (Dashboard → API; the anon key is public by design, RLS protects the data). **Never ship the service_role key.**
5. GDPR housekeeping: privacy notice + consent text (app sends `consent_version`, stored with timestamp), DPA with Supabase, data export/erasure available in the adult dashboard (edge functions below). Children's data = nickname, avatar, progress; no email, no birth date, no real name.

## Identity model
- **Adult**: email + password (`auth.users` → `profiles(role=adult)` + `adults` with `account_type` parent|teacher, `consent_version`, `consent_at`, unique 6-char `family_code`).
- **Child**: auth user with email `<username>.<familycode>@kids.m-bot.invalid` (non-deliverable, `email_confirm=true`) and password `<familycode>-<PIN>`; rows in `profiles(role=child)`, `children(guardian_id, username, avatar)`, `child_progress`. The app logs in with `supabase.auth.signInWithPassword` using that derived login. Persistent refresh tokens keep trusted devices logged in.
- **Robot**: `robots.hardware_id` (12 hex MAC) unique; owner = the adult (a child's robot = guardian's). `robot_sessions` links child ↔ robot.
- **XP/level**: never writable by clients (no INSERT/UPDATE grants on progress tables). `complete_activity` validates, awards XP from `content_activities`, recomputes level, evaluates achievements, writes `activity_log`.

## API
All table/RPC calls use the user's JWT (`Authorization: Bearer <access_token>`, `apikey: <anon key>`).
### RPC (`POST /rest/v1/rpc/<name>`)
| Function | Args | Returns |
|---|---|---|
| `get_my_state()` | – | child: `{role:'child', child_id, username, avatar, xp, level, level_id, current_activity_id, settings, completions[{activity_id,stars,completed_at}], achievements[{id,unlocked_at}], family_code, content_version}`; adult: `{role:'adult', id, account_type, family_code, consent_*, children:[same child shape]}` |
| `complete_activity(p_activity_id, p_client_event_id uuid, p_score int=100, p_robot_id uuid=null)` | child only | `{duplicate, xp_awarded, stars, xp, level, level_id, leveled_up, new_achievements[{id,title,icon}], next_activity_id}`. Idempotent on `client_event_id`; replaying an already-completed activity records a row but awards 0 XP. Errors: `P0001` prerequisite/level locked, `P0002` unknown activity, `42501` not a child |
| `update_settings(p_settings jsonb)` | child | merged settings (`{robot:{speed,trimL,trimR,safestop}}`) |
| `start_robot_session(p_hardware_id, p_fw_version)` | child/adult | `{session_id, robot_id, nickname}` (upserts robot; closes the caller's previous open session) |
| `end_robot_session(p_session_id)` | | void |
| `save_program(p_name, p_workspace jsonb, p_activity_id=null, p_id=null)` | child | program id (insert or update; ≤200 kB, ≤50 per child) |
| `grant_classroom_access(p_join_code, p_child_id)` | guardian | void (v1.1: consent step for teacher view) |
| `import_curriculum(p jsonb)` | **service_role only** | counts |
### Tables (PostgREST `GET /rest/v1/<table>`; RLS-filtered, read-only unless noted)
`content_levels`, `content_activities` (has `data` = full activity JSON), `content_achievements`, `content_meta`; `children`, `adults`, `child_progress`, `activity_completions`, `achievement_unlocks`, `activity_log` (child + guardian only), `robots` (owner/family; `nickname` updatable by owner), `robot_sessions`, `saved_programs` (child CRUD own; guardian read/delete), `classrooms` (teacher CRUD own), `classroom_members` (v1.1).
### Edge Functions (`POST /functions/v1/<name>`, adult JWT required, JSON)
| Function | Request | Response |
|---|---|---|
| `create-child` | `{username /^[a-z0-9]{3,16}$/, pin "6 digits", avatar?}` | `{child:{id,username,avatar}, family_code}`; 409 duplicate name / >10 children; 400 weak PIN (000000, 123456...) |
| `reset-child-pin` | `{child_id, pin}` | `{ok:true}` |
| `delete-child` | `{child_id}` | `{ok:true}` – cascades all the child's data |
| `delete-account` | `{confirm:"DELETE"}` | `{ok:true, deleted_children}` – GDPR erasure (adult + children + dependants; robots stay, owner cleared) |
| `export-data` | `{}` | JSON: account, children, progress, completions, unlocks, log, programs, robot sessions, robots (GDPR Art. 15/20) |

## Tests
```bash
service postgresql start            # Postgres 14+; needs a superuser role for the current user
backend/tests/run.sh                # scratch DB mbot_test, stub auth schema, migrations, seed, rls_test.sql
```
