-- RLS / RPC tests. Run via run.sh. Each check raises on failure; prints PASS lines.
create schema t;
create function t.ok(c boolean, msg text) returns void language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', msg; end if; raise notice 'PASS: %', msg; end $$;
create function t.act(u uuid) returns void language plpgsql as $$
begin perform set_config('request.jwt.claim.sub', coalesce(u::text,''), false); end $$;
grant usage on schema t to anon, authenticated;
grant execute on all functions in schema t to anon, authenticated;

\set parent1 '11111111-1111-1111-1111-111111111111'
\set parent2 '22222222-2222-2222-2222-222222222222'
\set teacher '33333333-3333-3333-3333-333333333333'
\set kidA    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
\set kidB    'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'
\set kidC    'cccccccc-cccc-cccc-cccc-cccccccccccc'

-- sign-ups (trigger creates profile + adult)
insert into auth.users(id,email,raw_user_meta_data) values
 (:'parent1','p1@example.com','{"account_type":"parent","consent_version":"2026-12"}'),
 (:'parent2','p2@example.com','{"account_type":"parent","consent_version":"2026-12"}'),
 (:'teacher','t@example.com','{"account_type":"teacher","consent_version":"2026-12"}');
-- reserved domain & missing consent rejected
do $$ begin
  begin insert into auth.users(email,raw_user_meta_data) values ('x.ABC123@kids.m-bot.invalid','{"consent_version":"1"}'); raise exception 'should fail';
  exception when raise_exception then if sqlerrm = 'should fail' then raise; end if; end;
  begin insert into auth.users(email,raw_user_meta_data) values ('y@example.com','{}'); raise exception 'should fail';
  exception when raise_exception then if sqlerrm = 'should fail' then raise; end if; end;
  -- a client-supplied "role":"child" in user metadata must NOT create a child
  insert into auth.users(email,raw_user_meta_data) values ('z@example.com','{"role":"child","consent_version":"1"}');
  perform t.ok((select count(*) from public.children) = 0, 'user_metadata role=child ignored; reserved domain + missing consent rejected');
end $$;
-- children created as the edge function would (app_metadata)
insert into auth.users(id,email,raw_app_meta_data) values
 (:'kidA','kida.x@kids.m-bot.invalid', jsonb_build_object('role','child','guardian_id',:'parent1','username','kida')),
 (:'kidB','kidb.x@kids.m-bot.invalid', jsonb_build_object('role','child','guardian_id',:'parent2','username','kidb')),
 (:'kidC','kidc.x@kids.m-bot.invalid', jsonb_build_object('role','child','guardian_id',:'parent1','username','kidc'));

----- kid A
set role authenticated;
select t.act(:'kidA');
select t.ok((select count(*) from public.children) = 1, 'child A sees only own children row');
select t.ok((select count(*) from public.child_progress) = 1, 'child A sees only own progress');
select t.ok((select count(*) from public.child_progress where child_id = :'kidB') = 0, 'child A cannot read child B progress');
select t.ok((select count(*) from public.activity_completions where child_id = :'kidB') = 0, 'child A cannot read B completions');
select t.ok((select count(*) from public.adults) = 1, 'child A sees only guardian adult row');
do $$ begin
  begin update public.child_progress set xp = 9999; raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'child A cannot UPDATE xp directly (no grant)');
  begin insert into public.activity_completions(child_id,activity_id,client_event_id) values (auth.uid(),'L1-A1',gen_random_uuid()); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'child A cannot INSERT completions directly');
  begin insert into public.content_levels(id,ord,title) values ('X',99,'x'); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'child A cannot write content');
  begin perform public.import_curriculum('{}'::jsonb); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'child A cannot call import_curriculum');
  begin perform public.compute_level(auth.uid(), 10); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'internal helper functions not callable by clients');
end $$;
-- RLS-filtered update affects 0 rows (policy absent => privilege error already); saved_programs of others
select public.save_program('mine', '{"blocks":[]}'::jsonb);
select t.ok((select count(*) from public.saved_programs) = 1, 'save_program stores a program');

-- prerequisites
do $$ declare r jsonb; begin
  begin perform public.complete_activity('L1-A2', gen_random_uuid(), 100); raise exception 'should fail';
  exception when sqlstate 'P0001' then null; end;
  perform t.ok(true, 'prerequisite enforced (L1-A2 before L1-A1)');
  begin perform public.complete_activity('L2-A1', gen_random_uuid(), 100); raise exception 'should fail';
  exception when sqlstate 'P0001' then null; end;
  perform t.ok(true, 'locked level/prereq enforced (L2-A1)');
  begin perform public.complete_activity('NOPE', gen_random_uuid(), 100); raise exception 'should fail';
  exception when sqlstate 'P0002' then null; end;
  perform t.ok(true, 'unknown activity rejected');
end $$;

-- idempotency
select set_config('t.ev1', gen_random_uuid()::text, false);
do $$ declare r1 jsonb; r2 jsonb; begin
  r1 := public.complete_activity('L1-A1', current_setting('t.ev1')::uuid, 100);
  r2 := public.complete_activity('L1-A1', current_setting('t.ev1')::uuid, 100);
  perform t.ok((r1->>'xp_awarded')::int = 20 and (r1->>'duplicate')::boolean = false, 'first completion awards 20 xp');
  perform t.ok((r2->>'duplicate')::boolean and (r2->>'xp')::int = 20, 'replayed client_event_id is idempotent (no extra xp)');
  r2 := public.complete_activity('L1-A1', gen_random_uuid(), 50);
  perform t.ok((r2->>'xp_awarded')::int = 0 and (r2->>'xp')::int = 20, 'replaying an activity with a new event gives no extra xp');
  perform t.ok((select count(*) from public.activity_completions where activity_id='L1-A1') = 2, 'replay recorded as separate completion row');
  perform t.ok((select current_activity_id from public.child_progress) = 'L1-A2', 'current_activity advances to L1-A2');
end $$;
-- other child's event id cannot be used
select t.act(:'kidC');
do $$ begin
  begin perform public.complete_activity('L1-A1', current_setting('t.ev1')::uuid, 100); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'child C cannot replay child A event id');
end $$;
select t.act(:'kidA');

-- level up path through level 1 (xp 20+20+20+30+40 = 130 >= 90) then final challenge opens L2
do $$ declare r jsonb; ids text[] := array['L1-A2','L1-A3','L1-A4','L1-A5']; i text; lvl_before int; begin
  select level into lvl_before from public.child_progress;
  perform t.ok(lvl_before = 1, 'starts at level 1');
  foreach i in array ids loop r := public.complete_activity(i, gen_random_uuid(), 95); end loop;
  perform t.ok((r->>'leveled_up')::boolean and (r->>'level')::int = 2 and r->>'level_id' = 'L2', 'level-up to L2 after L1 final + xp >= 90');
  perform t.ok((r->>'xp')::int = 130, 'xp total 130');
  perform t.ok(exists (select 1 from jsonb_array_elements(r->'new_achievements') a where a->>'id' = 'level1-done'), 'level1-done achievement unlocked on final');
  perform t.ok((select count(*) from public.achievement_unlocks) >= 4, 'achievements recorded (first-drive, connected, xp-100, level1-done)');
  perform t.ok((select count(*) from public.activity_log where event = 'level_up') = 1, 'level_up in activity_log');
  perform t.ok(public.complete_activity('L2-A1', gen_random_uuid(), 100)->>'xp_awarded' = '20', 'L2 activity now allowed');
  perform t.ok((public.get_my_state()->>'role') = 'child' and (public.get_my_state()->>'family_code') is not null, 'get_my_state (child) works');
end $$;

----- kid B / isolation
select t.act(:'kidB');
select t.ok((select xp from public.child_progress) = 0, 'child B has own untouched progress (xp 0)');
select t.ok((select count(*) from public.saved_programs) = 0, 'child B cannot see A programs');
select t.ok((select count(*) from public.achievement_unlocks) = 0, 'child B sees no unlocks of A');
select t.ok((select count(*) from public.activity_log) = 0, 'child B sees no log of A');

----- parents
select t.act(:'parent1');
select t.ok((select count(*) from public.children) = 2, 'parent 1 sees exactly own 2 children');
select t.ok((select count(*) from public.child_progress) = 2 and (select max(xp) from public.child_progress) = 150, 'parent 1 sees progress of own children');
select t.ok((select count(*) from public.saved_programs) = 1, 'parent 1 can read child program');
select t.ok(jsonb_array_length(public.get_my_state()->'children') = 2, 'get_my_state (adult) lists 2 children');
select t.ok((select count(*) from public.adults) = 1, 'parent 1 sees only own adult row');
do $$ begin
  begin update public.child_progress set xp = 1; raise exception 'should fail'; exception when insufficient_privilege then null; end;
  begin perform public.complete_activity('L1-A1', gen_random_uuid(), 100); raise exception 'should fail'; exception when insufficient_privilege then null; end;
  perform t.ok(true, 'parent cannot write xp nor complete activities');
end $$;
select t.act(:'parent2');
select t.ok((select count(*) from public.children) = 1 and (select username from public.children) = 'kidb', 'parent 2 sees only child B');
select t.ok((select count(*) from public.activity_completions) = 0, 'parent 2 sees no completions of A');

----- teacher (v1.1): no access until guardian grants
select t.act(:'teacher');
select t.ok((select count(*) from public.child_progress) = 0, 'teacher sees nothing before consent');
insert into public.classrooms(teacher_id,name) values (:'teacher','Class 5a');
select t.act(:'parent1');
do $$ declare code text; begin
  select join_code into code from (select join_code from public.classrooms) x; -- parent cannot see classrooms
  if code is not null then raise exception 'FAIL parent saw classroom'; end if;
end $$;
reset role;
select set_config('t.code', (select join_code from public.classrooms), false);
set role authenticated;
select t.act(:'parent1');
select public.grant_classroom_access(current_setting('t.code'), :'kidA');
do $$ begin
  begin perform public.grant_classroom_access(current_setting('t.code'), 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'); raise exception 'should fail';
  exception when insufficient_privilege then null; end;
  perform t.ok(true, 'guardian cannot grant access for someone else''s child');
end $$;
select t.act(:'teacher');
select t.ok((select count(*) from public.child_progress) = 1 and (select xp from public.child_progress) = 150, 'teacher sees only consented member progress');
select t.ok((select count(*) from public.activity_log) = 0, 'teacher cannot read detailed activity_log');

----- robots
select t.act(:'kidA');
do $$ declare s jsonb; s2 jsonb; begin
  s := public.start_robot_session('aabbccddeeff', '1.0.0');
  s2 := public.start_robot_session('AABBCCDDEEFF', '1.0.1');
  perform t.ok((select count(*) from public.robots) = 1, 'robot upsert by hardware_id (case-insensitive)');
  perform t.ok((select count(*) from public.robot_sessions where ended_at is null) = 1, 'previous open session closed on new session');
  perform public.end_robot_session((s2->>'session_id')::uuid);
  perform t.ok((select count(*) from public.robot_sessions where ended_at is null) = 0, 'end_robot_session works');
  begin perform public.start_robot_session('nothex', null); raise exception 'should fail'; exception when sqlstate '22023' then null; end;
  perform t.ok(true, 'bad hardware id rejected');
  perform t.ok((public.complete_activity('L2-A3', gen_random_uuid(), 100, (s->>'robot_id')::uuid)->>'xp_awarded')::int = 30, 'completion with robot id');
end $$;
select t.act(:'kidB');
select t.ok((select count(*) from public.robots) = 0, 'child B (other family) cannot see robot of family A');
select t.act(:'parent1');
select t.ok((select count(*) from public.robots) = 1, 'parent 1 sees family robot');

----- optional ARM track (level "ARM" is outside the linear chain)
reset role;
insert into auth.users(id,email,raw_app_meta_data) values ('dddddddd-dddd-dddd-dddd-dddddddddddd','kidd.x@kids.m-bot.invalid',
  jsonb_build_object('role','child','guardian_id',:'parent2','username','kidd'));
select t.ok((select optional from public.content_levels where id = 'ARM'), 'ARM level imported as optional');
select set_config('t.core', (select string_agg(a.id, ',' order by l.ord, a.ord) from public.content_activities a
  join public.content_levels l on l.id = a.level_id where a.active and l.ord <= 4), false);
set role authenticated;
select t.act('dddddddd-dddd-dddd-dddd-dddddddddddd');
do $$ declare ids text[] := string_to_array(current_setting('t.core'), ','); i text; r jsonb; lvl int; begin
  foreach i in array ids loop
    if i = 'L4-A6' then
      begin perform public.complete_activity('ARM-A1', gen_random_uuid(), 100); raise exception 'should fail';
      exception when sqlstate 'P0001' then null; end;
      perform t.ok(true, 'ARM locked before L4-A6');
    end if;
    r := public.complete_activity(i, gen_random_uuid(), 100);
  end loop;
  lvl := (r->>'level')::int;
  perform t.ok(lvl = 5, 'L5 open after L4 (ARM not required)');
  foreach i in array array['ARM-A1','ARM-A2','ARM-A3','ARM-A4','ARM-A5'] loop r := public.complete_activity(i, gen_random_uuid(), 100); end loop;
  perform t.ok((select count(*) from public.activity_completions where activity_id like 'ARM-%') = 5
    and (select count(*) from public.activity_completions where activity_id like 'L5-%') = 0, 'ARM track completable after L4-A6 without L5');
  perform t.ok((r->>'level')::int = lvl and r->>'level_id' = 'L5' and not (r->>'leveled_up')::boolean, 'ARM never becomes the current level');
  perform t.ok(r->>'next_activity_id' like 'L5-%', 'next activity stays in the core chain');
  perform t.ok((select count(*) from public.achievement_unlocks where achievement_id in ('first-grab','sample-return')) = 2, 'arm achievements unlocked');
  perform t.ok((public.complete_activity('L5-A1', gen_random_uuid(), 100)->>'xp_awarded')::int > 0, 'L5 unlock unaffected');
end $$;
reset role;
delete from auth.users where id = 'dddddddd-dddd-dddd-dddd-dddddddddddd';

----- anon
reset role; set role anon; select t.act(null);
do $$ begin
  begin perform count(*) from public.children; raise exception 'should fail'; exception when insufficient_privilege then null; end;
  begin perform public.get_my_state(); raise exception 'should fail'; exception when insufficient_privilege then null; end;
  perform t.ok(true, 'anon has no access to tables or RPCs');
end $$;

----- cascade delete (GDPR): deleting the auth user removes all child data
reset role;
delete from auth.users where id = :'kidA';
select t.ok((select count(*) from public.activity_completions) = 0 and (select count(*) from public.saved_programs) = 0
  and (select count(*) from public.achievement_unlocks) = 0 and (select count(*) from public.activity_log) = 0, 'deleting auth user cascades all child data');
delete from auth.users where id = :'parent1';
select t.ok((select count(*) from public.children where guardian_id = :'parent1') = 0 and (select count(*) from public.children) = 1, 'deleting adult cascades their children');
select t.ok((select owner_adult_id from public.robots) is null, 'robot survives adult deletion, unowned');
\echo ALL TESTS PASSED
