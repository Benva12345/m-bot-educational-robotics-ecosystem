-- RPCs. SECURITY DEFINER with fixed search_path; every one checks auth.uid() itself.

-- Is level complete? (its final challenge is done; if no final is marked, every active activity is done)
create function public.level_complete(p_child uuid, p_level text) returns boolean
language sql stable security definer set search_path = public, pg_temp as $$
  select case when exists (select 1 from content_activities where level_id = p_level and active and is_final)
    then not exists (select 1 from content_activities a where a.level_id = p_level and a.active and a.is_final
          and not exists (select 1 from activity_completions c where c.child_id = p_child and c.activity_id = a.id))
    else not exists (select 1 from content_activities a where a.level_id = p_level and a.active
          and not exists (select 1 from activity_completions c where c.child_id = p_child and c.activity_id = a.id))
  end $$;

-- level = highest level reachable by consecutive unlocking: xp >= xpToUnlock AND previous level complete.
create function public.compute_level(p_child uuid, p_xp int, out o_ord int, out o_id text)
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare r record; prev text := null;
begin
  o_ord := 1; o_id := null;
  for r in select id, ord, xp_to_unlock from content_levels where active order by ord loop
    if prev is null then
      o_ord := r.ord; o_id := r.id;           -- first level always unlocked
    elsif p_xp >= r.xp_to_unlock and public.level_complete(p_child, prev) then
      o_ord := r.ord; o_id := r.id;
    else
      exit;
    end if;
    prev := r.id;
  end loop;
end $$;

-- next activity the child can do now: first not-completed activity (level order, activity order) whose requires are met
create function public.next_activity(p_child uuid, p_level_ord int) returns text
language sql stable security definer set search_path = public, pg_temp as $$
  select a.id from content_activities a join content_levels l on l.id = a.level_id
  where a.active and l.active and l.ord <= p_level_ord
    and not exists (select 1 from activity_completions c where c.child_id = p_child and c.activity_id = a.id)
    and not exists (select 1 from unnest(a.requires) rq where not exists
          (select 1 from activity_completions c2 where c2.child_id = p_child and c2.activity_id = rq))
  order by l.ord, a.ord limit 1 $$;

-- achievement rule evaluation. Rules: {kind:activity,activity} {kind:level,level} {kind:xp,min}
-- {kind:count,of:"activities",activityType?,completionKind?,level?,min}
-- "level" rule = that level is COMPLETE (its final challenge done).
create function public.achievement_met(p_child uuid, p_rule jsonb) returns boolean
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare k text := p_rule->>'kind'; n int;
begin
  if k = 'activity' then
    return exists (select 1 from activity_completions where child_id = p_child
                   and activity_id = coalesce(p_rule->>'activity', p_rule->>'activityId', p_rule->>'id'));
  elsif k = 'xp' then
    return (select xp from child_progress where child_id = p_child) >= coalesce((p_rule->>'min')::int, (p_rule->>'xp')::int, 2147483647);
  elsif k = 'level' then
    return public.level_complete(p_child, p_rule->>'level');
  elsif k = 'count' then
    select count(distinct c.activity_id) into n
      from activity_completions c join content_activities a on a.id = c.activity_id
      where c.child_id = p_child
        and (p_rule->>'activityType' is null or a.type = p_rule->>'activityType')
        and (p_rule->>'completionKind' is null or a.completion_kind = p_rule->>'completionKind')
        and (p_rule->>'level' is null or a.level_id = p_rule->>'level');
    return n >= coalesce((p_rule->>'min')::int, 2147483647);
  end if;
  return false;
end $$;

create function public.child_state_json(p_child uuid) returns jsonb
language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'child_id', c.id, 'username', c.username, 'avatar', c.avatar,
    'xp', p.xp, 'level', p.level, 'level_id', p.level_id,
    'current_activity_id', p.current_activity_id, 'last_activity_at', p.last_activity_at,
    'settings', p.settings,
    'completions', coalesce((select jsonb_agg(jsonb_build_object('activity_id', activity_id, 'stars', best, 'completed_at', first_at))
        from (select activity_id, max(stars) best, min(completed_at) first_at from activity_completions where child_id = c.id group by activity_id) t), '[]'::jsonb),
    'achievements', coalesce((select jsonb_agg(jsonb_build_object('id', achievement_id, 'unlocked_at', unlocked_at)) from achievement_unlocks where child_id = c.id), '[]'::jsonb))
  from children c join child_progress p on p.child_id = c.id where c.id = p_child $$;

create function public.get_my_state() returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare v_uid uuid := auth.uid(); a adults%rowtype; res jsonb;
begin
  if v_uid is null then raise exception 'not authenticated' using errcode = '28000'; end if;
  select * into a from adults where id = v_uid;
  if found then
    return jsonb_build_object('role','adult','id',a.id,'account_type',a.account_type,'display_name',a.display_name,
      'family_code',a.family_code,'consent_version',a.consent_version,'consent_at',a.consent_at,
      'children', coalesce((select jsonb_agg(public.child_state_json(c.id) order by c.created_at) from children c where c.guardian_id = a.id), '[]'::jsonb));
  end if;
  res := public.child_state_json(v_uid);
  if res is null then raise exception 'no profile' using errcode = 'P0002'; end if;
  return res || jsonb_build_object('role','child',
    'family_code', (select family_code from adults where id = public.my_guardian()),
    'content_version', (select version from content_meta));
end $$;

create function public.complete_activity(p_activity_id text, p_client_event_id uuid, p_score int default 100, p_robot_id uuid default null)
returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare
  v_child uuid := auth.uid(); v_act content_activities%rowtype; v_prog child_progress%rowtype;
  v_old_level int; v_new_level int; v_new_level_id text; v_first boolean; v_xp int; v_stars int; v_score int;
  v_ach record; v_new_ach jsonb := '[]'::jsonb; v_dupe uuid; v_robot uuid; v_req text;
begin
  if v_child is null or not exists (select 1 from children where id = v_child) then
    raise exception 'only children can complete activities' using errcode = '42501';
  end if;
  select * into v_prog from child_progress where child_id = v_child for update;  -- serialise per child
  -- idempotency
  select child_id into v_dupe from activity_completions where client_event_id = p_client_event_id;
  if found then
    if v_dupe <> v_child then raise exception 'event id conflict' using errcode = '42501'; end if;
    return jsonb_build_object('duplicate', true, 'xp_awarded', 0, 'xp', v_prog.xp, 'level', v_prog.level, 'level_id', v_prog.level_id,
      'leveled_up', false, 'new_achievements', '[]'::jsonb, 'next_activity_id', v_prog.current_activity_id);
  end if;
  select * into v_act from content_activities where id = p_activity_id and active;
  if not found then raise exception 'unknown activity %', p_activity_id using errcode = 'P0002'; end if;
  if (select ord from content_levels where id = v_act.level_id) > v_prog.level then
    raise exception 'level locked' using errcode = 'P0001';
  end if;
  foreach v_req in array v_act.requires loop
    if not exists (select 1 from activity_completions where child_id = v_child and activity_id = v_req) then
      raise exception 'prerequisite not completed: %', v_req using errcode = 'P0001';
    end if;
  end loop;
  v_score := greatest(0, least(100, coalesce(p_score, 100)));
  v_stars := case when v_score >= 90 then 3 when v_score >= 60 then 2 else 1 end;
  v_first := not exists (select 1 from activity_completions where child_id = v_child and activity_id = p_activity_id);
  v_xp := case when v_first then v_act.xp else 0 end;
  select r.id into v_robot from robots r where r.id = p_robot_id
     and (r.owner_adult_id = public.my_guardian());   -- only link robots of own family
  insert into activity_completions(child_id, activity_id, score, stars, xp_awarded, robot_id, client_event_id)
    values (v_child, p_activity_id, v_score, v_stars, v_xp, v_robot, p_client_event_id);
  v_old_level := v_prog.level;
  update child_progress set xp = xp + v_xp, last_activity_at = now(), updated_at = now() where child_id = v_child
    returning * into v_prog;
  select o_ord, o_id into v_new_level, v_new_level_id from public.compute_level(v_child, v_prog.xp);
  -- never go down
  if v_new_level < v_old_level then v_new_level := v_old_level; v_new_level_id := v_prog.level_id; end if;
  update child_progress set level = v_new_level, level_id = v_new_level_id,
     current_activity_id = public.next_activity(v_child, v_new_level) where child_id = v_child
    returning * into v_prog;
  insert into activity_log(child_id, event, ref, xp_delta, data)
    values (v_child, 'activity_completed', p_activity_id, v_xp, jsonb_build_object('score', v_score, 'stars', v_stars, 'first', v_first));
  if v_new_level > v_old_level then
    insert into activity_log(child_id, event, ref) values (v_child, 'level_up', v_new_level_id);
  end if;
  for v_ach in select * from content_achievements a where a.active
      and not exists (select 1 from achievement_unlocks u where u.child_id = v_child and u.achievement_id = a.id) loop
    if public.achievement_met(v_child, v_ach.rule) then
      insert into achievement_unlocks(child_id, achievement_id) values (v_child, v_ach.id);
      insert into activity_log(child_id, event, ref) values (v_child, 'achievement', v_ach.id);
      v_new_ach := v_new_ach || jsonb_build_object('id', v_ach.id, 'title', v_ach.title, 'icon', v_ach.icon);
    end if;
  end loop;
  return jsonb_build_object('duplicate', false, 'xp_awarded', v_xp, 'stars', v_stars, 'xp', v_prog.xp,
    'level', v_prog.level, 'level_id', v_prog.level_id, 'leveled_up', v_new_level > v_old_level,
    'new_achievements', v_new_ach, 'next_activity_id', v_prog.current_activity_id);
end $$;

create function public.update_settings(p_settings jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if not public.is_child() then raise exception 'only children' using errcode = '42501'; end if;
  if jsonb_typeof(p_settings) <> 'object' or pg_column_size(p_settings) > 4000 then raise exception 'bad settings'; end if;
  update child_progress set settings = settings || p_settings, updated_at = now() where child_id = auth.uid();
  return (select settings from child_progress where child_id = auth.uid());
end $$;

create function public.start_robot_session(p_hardware_id text, p_fw_version text default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare v_hw text := upper(p_hardware_id); v_uid uuid := auth.uid(); v_owner uuid; v_robot robots%rowtype; v_sid uuid; v_child boolean;
begin
  if v_hw !~ '^[0-9A-F]{12}$' then raise exception 'bad hardware id' using errcode = '22023'; end if;
  v_child := public.is_child();
  if not v_child and not public.is_adult() then raise exception 'not authenticated' using errcode = '28000'; end if;
  v_owner := case when v_child then public.my_guardian() else v_uid end;
  insert into robots(hardware_id, fw_version, owner_adult_id, last_seen_at)
    values (v_hw, left(p_fw_version, 20), v_owner, now())
    on conflict (hardware_id) do update set fw_version = coalesce(left(p_fw_version, 20), robots.fw_version),
       last_seen_at = now(), owner_adult_id = coalesce(robots.owner_adult_id, excluded.owner_adult_id)
    returning * into v_robot;
  update robot_sessions set ended_at = now() where ended_at is null and robot_id = v_robot.id
     and (child_id = v_uid or adult_id = v_uid);
  insert into robot_sessions(robot_id, child_id, adult_id)
    values (v_robot.id, case when v_child then v_uid end, case when not v_child then v_uid end) returning id into v_sid;
  return jsonb_build_object('session_id', v_sid, 'robot_id', v_robot.id, 'nickname', v_robot.nickname);
end $$;

create function public.end_robot_session(p_session_id uuid) returns void
language sql security definer set search_path = public, pg_temp as $$
  update robot_sessions set ended_at = now() where id = p_session_id and ended_at is null
    and (child_id = auth.uid() or adult_id = auth.uid()) $$;

create function public.save_program(p_name text, p_workspace jsonb, p_activity_id text default null, p_id uuid default null) returns uuid
language plpgsql security definer set search_path = public, pg_temp as $$
declare v_id uuid;
begin
  if not public.is_child() then raise exception 'only children' using errcode = '42501'; end if;
  if pg_column_size(p_workspace) > 200000 then raise exception 'program too large' using errcode = '54000'; end if;
  if p_id is not null and exists (select 1 from saved_programs where id = p_id and child_id = auth.uid()) then
    update saved_programs set name = left(p_name, 60), workspace = p_workspace, activity_id = coalesce(p_activity_id, activity_id), updated_at = now()
      where id = p_id returning id into v_id;
  else
    if (select count(*) from saved_programs where child_id = auth.uid()) >= 50 then
      raise exception 'too many saved programs' using errcode = '54000'; end if;
    insert into saved_programs(child_id, name, workspace, activity_id) values (auth.uid(), left(p_name, 60), p_workspace, p_activity_id)
      returning id into v_id;
  end if;
  return v_id;
end $$;

-- v1.1: guardian grants a teacher's classroom access to their child (consent step)
create function public.grant_classroom_access(p_join_code text, p_child_id uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare v_class uuid;
begin
  if not public.is_guardian_of(p_child_id) then raise exception 'not your child' using errcode = '42501'; end if;
  select id into v_class from classrooms where join_code = upper(p_join_code);
  if not found then raise exception 'unknown class code' using errcode = 'P0002'; end if;
  insert into classroom_members(classroom_id, child_id, granted_by) values (v_class, p_child_id, auth.uid()) on conflict do nothing;
end $$;

-- content import (service_role only): select import_curriculum('<json>'::jsonb)
create function public.import_curriculum(p jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare l jsonb; a jsonb; ac jsonb;
begin
  if jsonb_typeof(p->'levels') <> 'array' or jsonb_typeof(p->'activities') <> 'array' then raise exception 'invalid curriculum'; end if;
  update content_levels set active = false, ord = ord + 100000;   -- avoid unique(ord) clashes while re-ordering
  for l in select * from jsonb_array_elements(p->'levels') loop
    insert into content_levels(id, ord, title, description, xp_to_unlock, color, icon, active)
    values (l->>'id', (l->>'order')::int, l->>'title', l->>'description', coalesce((l->>'xpToUnlock')::int, 0), l->>'color', l->>'icon', true)
    on conflict (id) do update set ord = excluded.ord, title = excluded.title, description = excluded.description,
      xp_to_unlock = excluded.xp_to_unlock, color = excluded.color, icon = excluded.icon, active = true;
  end loop;
  update content_activities set active = false;
  for a in select * from jsonb_array_elements(p->'activities') loop
    insert into content_activities(id, level_id, ord, type, title, summary, xp, requires, is_final, completion_kind, data, active)
    values (a->>'id', a->>'level', (a->>'order')::int, a->>'type', a->>'title', a->>'summary', coalesce((a->>'xp')::int, 0),
      coalesce((select array_agg(x) from jsonb_array_elements_text(coalesce(a->'requires','[]'::jsonb)) x), '{}'),
      coalesce((a->>'final')::boolean, false), a#>>'{completion,kind}', a, true)
    on conflict (id) do update set level_id = excluded.level_id, ord = excluded.ord, type = excluded.type, title = excluded.title,
      summary = excluded.summary, xp = excluded.xp, requires = excluded.requires, is_final = excluded.is_final,
      completion_kind = excluded.completion_kind, data = excluded.data, active = true;
  end loop;
  update content_achievements set active = false;
  for ac in select * from jsonb_array_elements(coalesce(p->'achievements','[]'::jsonb)) loop
    insert into content_achievements(id, title, description, icon, rule, active)
    values (ac->>'id', ac->>'title', ac->>'description', ac->>'icon', ac->'rule', true)
    on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon, rule = excluded.rule, active = true;
  end loop;
  insert into content_meta(id, version) values (1, coalesce((p->>'version')::int, 1))
    on conflict (id) do update set version = excluded.version, imported_at = now();
  return jsonb_build_object('levels', jsonb_array_length(p->'levels'), 'activities', jsonb_array_length(p->'activities'),
                            'achievements', jsonb_array_length(coalesce(p->'achievements','[]'::jsonb)));
end $$;

-- grants: PUBLIC gets EXECUTE on new functions by default, so revoke everything, then grant explicitly
revoke all on all functions in schema public from public, anon, authenticated;
grant execute on function public.import_curriculum(jsonb) to service_role;
grant execute on function public.is_adult(), public.is_child(), public.is_guardian_of(uuid), public.is_teacher_of(uuid),
  public.can_view_child(uuid), public.my_guardian() to authenticated;   -- used inside RLS policies
grant execute on function public.get_my_state(), public.complete_activity(text,uuid,int,uuid), public.update_settings(jsonb),
  public.start_robot_session(text,text), public.end_robot_session(uuid), public.save_program(text,jsonb,text,uuid),
  public.grant_classroom_access(text,uuid) to authenticated;
grant usage on schema public to anon, authenticated, service_role;
