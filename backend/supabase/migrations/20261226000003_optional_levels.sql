-- Optional levels (e.g. the ARM add-on track) sit outside the linear level chain: they unlock by xp_to_unlock plus
-- activity prerequisites, never block the next core level and never become the child's current level.
-- `create or replace` keeps the grants from 0002. Re-run the seed afterwards so content_levels.optional is filled.
alter table public.content_levels add column optional boolean not null default false;

create or replace function public.compute_level(p_child uuid, p_xp int, out o_ord int, out o_id text)
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare r record; prev text := null;
begin
  o_ord := 1; o_id := null;
  for r in select id, ord, xp_to_unlock from content_levels where active and not optional order by ord loop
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

create or replace function public.next_activity(p_child uuid, p_level_ord int) returns text
language sql stable security definer set search_path = public, pg_temp as $$
  select a.id from content_activities a join content_levels l on l.id = a.level_id
  where a.active and l.active and not l.optional and l.ord <= p_level_ord
    and not exists (select 1 from activity_completions c where c.child_id = p_child and c.activity_id = a.id)
    and not exists (select 1 from unnest(a.requires) rq where not exists
          (select 1 from activity_completions c2 where c2.child_id = p_child and c2.activity_id = rq))
  order by l.ord, a.ord limit 1 $$;

create or replace function public.complete_activity(p_activity_id text, p_client_event_id uuid, p_score int default 100, p_robot_id uuid default null)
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
  -- optional (bonus) levels: xp_to_unlock + prerequisites only; core levels: the child's level number
  if (select case when optional then v_prog.xp < xp_to_unlock else ord > v_prog.level end from content_levels where id = v_act.level_id) then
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

create or replace function public.import_curriculum(p jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare l jsonb; a jsonb; ac jsonb;
begin
  if jsonb_typeof(p->'levels') <> 'array' or jsonb_typeof(p->'activities') <> 'array' then raise exception 'invalid curriculum'; end if;
  update content_levels set active = false, ord = ord + 100000;   -- avoid unique(ord) clashes while re-ordering
  for l in select * from jsonb_array_elements(p->'levels') loop
    insert into content_levels(id, ord, title, description, xp_to_unlock, color, icon, optional, active)
    values (l->>'id', (l->>'order')::int, l->>'title', l->>'description', coalesce((l->>'xpToUnlock')::int, 0), l->>'color', l->>'icon', coalesce((l->>'optional')::boolean, false), true)
    on conflict (id) do update set ord = excluded.ord, title = excluded.title, description = excluded.description,
      xp_to_unlock = excluded.xp_to_unlock, color = excluded.color, icon = excluded.icon, optional = excluded.optional, active = true;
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
