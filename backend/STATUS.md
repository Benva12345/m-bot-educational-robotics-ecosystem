# backend/ STATUS
## Done
- Migrations: full schema (profiles, adults, children, classrooms + members [v1.1], robots, robot_sessions, child_progress, activity_completions, achievement_unlocks, activity_log, saved_programs, content_levels/activities/achievements/meta), RLS on every table, least-privilege grants (clients cannot write xp/level/completions), signup trigger (children only via app_metadata; reserved child domain and missing consent rejected).
- RPCs: get_my_state, complete_activity (idempotent, prerequisites + level gate, XP from content, level recompute, achievement rules activity/level/xp/count, activity_log), update_settings, start/end_robot_session, save_program, grant_classroom_access, import_curriculum (service only).
- Curriculum specifics implemented in SQL: `final` flag (`is_final`), level unlock = xpToUnlock AND previous level's final challenge done (all activities if no final); achievement `level` rule = that level is complete; `count{of:'activities',activityType?,completionKind?,min}`.
- Edge functions (5) + shared helpers; config.toml auth reference; seed generator (`seed/seed_content.mjs` -> `import_curriculum`); README.
- Migration 0003: `content_levels.optional`; optional levels unlock by XP + prerequisites and never affect the level chain. Re-seed after applying.

## Verified
- `tests/run.sh` on local PostgreSQL 16 with a stub auth schema: 61 assertions pass (A cannot read B; direct UPDATE of xp / INSERT of completions denied; anon denied; idempotent replay; other child's event id rejected; prerequisites + level lock; XP once; level-up L1->L2; achievements; parent sees only own children; teacher sees only consented members, not activity_log; robot upsert/sessions; cascade delete of child and adult).
- Real content/curriculum.json (5 levels, 28 activities, 18 achievements) imports cleanly.
- Edge functions type-check with `deno check` (supabase-js via `npm:` specifier).
## NOT verified / open
- Not run against real Supabase (no project/network): GoTrue behaviour (createUser with app_metadata trigger, password rules, rate limits), edge function runtime, CORS, `supabase db push`. The auth stub only models auth.users + auth.uid().
- PIN brute force: 6-digit PIN protected only by Supabase auth rate limits; consider a lockout/CAPTCHA edge function before launch.
- reset-child-pin does not revoke the child's existing refresh tokens (admin sign-out needs the user's JWT); acceptable for v1, document or add `auth.admin` session purge.
- Teacher/classroom: schema + RLS + grant RPC only (v1.1); no UI, no join flow tests beyond basic.
- Consent text/versioning is a placeholder; DPA, retention policy and a data-processing record are business tasks.
- Robot ownership is first-come (first adult/child family to connect claims `owner_adult_id`); transfer/unclaim flow not built.
