-- M-Bot schema. Auth users: adults (email) and children (synthetic login).
-- All progress writes go through SECURITY DEFINER RPCs (see 0002); clients only get SELECT on most tables.

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  role text not null check (role in ('adult','child')),
  created_at timestamptz not null default now()
);

create table public.adults (
  id uuid primary key references public.profiles(id) on delete cascade,
  account_type text not null check (account_type in ('parent','teacher')),
  display_name text check (char_length(display_name) <= 60),
  consent_version text not null,
  consent_at timestamptz not null default now(),
  family_code text not null unique check (family_code ~ '^[A-Z0-9]{6}$'),
  created_at timestamptz not null default now()
);

create table public.children (
  id uuid primary key references public.profiles(id) on delete cascade,
  guardian_id uuid not null references public.adults(id) on delete cascade,
  username text not null check (username ~ '^[a-z0-9]{3,16}$'),
  avatar text not null default 'robot' check (char_length(avatar) <= 40),
  created_at timestamptz not null default now(),
  unique (guardian_id, username)
);
create index on public.children (guardian_id);

-- v1.1 feature (teacher view). Tables + RLS exist; UI is not shipped in v1.
create table public.classrooms (
  id uuid primary key default gen_random_uuid(),
  teacher_id uuid not null references public.adults(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 60),
  join_code text not null unique default upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8)),
  created_at timestamptz not null default now()
);
create table public.classroom_members (
  classroom_id uuid not null references public.classrooms(id) on delete cascade,
  child_id uuid not null references public.children(id) on delete cascade,
  granted_by uuid not null references public.adults(id) on delete cascade, -- the guardian who consented
  granted_at timestamptz not null default now(),
  primary key (classroom_id, child_id)
);
create index on public.classroom_members (child_id);

create table public.robots (
  id uuid primary key default gen_random_uuid(),
  hardware_id text not null unique check (hardware_id ~ '^[0-9A-F]{12}$'),
  nickname text check (char_length(nickname) <= 30),
  fw_version text,
  owner_adult_id uuid references public.adults(id) on delete set null,
  last_seen_at timestamptz,
  created_at timestamptz not null default now()
);
create table public.robot_sessions (
  id uuid primary key default gen_random_uuid(),
  robot_id uuid not null references public.robots(id) on delete cascade,
  child_id uuid references public.children(id) on delete cascade,
  adult_id uuid references public.adults(id) on delete cascade,
  started_at timestamptz not null default now(),
  ended_at timestamptz
);
create index on public.robot_sessions (child_id);
create index on public.robot_sessions (robot_id);

-- content (seeded from content/curriculum.json via import_curriculum)
create table public.content_levels (
  id text primary key,
  ord int not null unique,
  title text not null,
  description text,
  xp_to_unlock int not null default 0,
  color text, icon text,
  active boolean not null default true
);
create table public.content_activities (
  id text primary key,
  level_id text not null references public.content_levels(id),
  ord int not null,
  type text not null check (type in ('lesson','challenge','quiz','program')),
  title text not null,
  summary text,
  xp int not null default 0 check (xp >= 0 and xp <= 1000),
  requires text[] not null default '{}',
  is_final boolean not null default false,       -- level's final challenge ("final": true)
  completion_kind text,                          -- completion.kind (manual|quiz|drive|program|sensor)
  data jsonb not null default '{}'::jsonb,       -- full activity JSON (steps + completion; client renders it)
  active boolean not null default true
);
create index on public.content_activities (level_id, ord);
create table public.content_achievements (
  id text primary key,
  title text not null,
  description text,
  icon text,
  rule jsonb not null,
  active boolean not null default true
);
create table public.content_meta (
  id int primary key default 1 check (id = 1),
  version int not null,
  imported_at timestamptz not null default now()
);

create table public.child_progress (
  child_id uuid primary key references public.children(id) on delete cascade,
  level int not null default 1,
  level_id text,
  xp int not null default 0 check (xp >= 0),
  current_activity_id text,
  last_activity_at timestamptz,
  settings jsonb not null default '{}'::jsonb,   -- e.g. {"robot":{"speed":60,"trimL":0,"trimR":0,"safestop":true}}
  updated_at timestamptz not null default now()
);
create table public.activity_completions (
  id uuid primary key default gen_random_uuid(),
  child_id uuid not null references public.children(id) on delete cascade,
  activity_id text not null references public.content_activities(id),
  completed_at timestamptz not null default now(),
  score int not null default 100 check (score between 0 and 100),
  stars int not null default 1 check (stars between 0 and 3),
  xp_awarded int not null default 0,
  robot_id uuid references public.robots(id) on delete set null,
  client_event_id uuid not null unique
);
create index on public.activity_completions (child_id, activity_id);
create table public.achievement_unlocks (
  child_id uuid not null references public.children(id) on delete cascade,
  achievement_id text not null references public.content_achievements(id),
  unlocked_at timestamptz not null default now(),
  primary key (child_id, achievement_id)
);
create table public.activity_log (
  id bigint generated always as identity primary key,
  child_id uuid not null references public.children(id) on delete cascade,
  event text not null,
  ref text,
  xp_delta int not null default 0,
  data jsonb,
  created_at timestamptz not null default now()
);
create index on public.activity_log (child_id, created_at desc);
create table public.saved_programs (
  id uuid primary key default gen_random_uuid(),
  child_id uuid not null references public.children(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 60),
  activity_id text,
  workspace jsonb not null,
  updated_at timestamptz not null default now()
);
create index on public.saved_programs (child_id);

-- helper predicates (SECURITY DEFINER so policies do not recurse through RLS)
create function public.is_adult() returns boolean language sql stable security definer set search_path = public, pg_temp
as $$ select exists (select 1 from public.adults where id = auth.uid()) $$;
create function public.is_child() returns boolean language sql stable security definer set search_path = public, pg_temp
as $$ select exists (select 1 from public.children where id = auth.uid()) $$;
create function public.is_guardian_of(p_child uuid) returns boolean language sql stable security definer set search_path = public, pg_temp
as $$ select exists (select 1 from public.children where id = p_child and guardian_id = auth.uid()) $$;
create function public.is_teacher_of(p_child uuid) returns boolean language sql stable security definer set search_path = public, pg_temp
as $$ select exists (select 1 from public.classroom_members m join public.classrooms c on c.id = m.classroom_id
        where m.child_id = p_child and c.teacher_id = auth.uid()) $$;
create function public.can_view_child(p_child uuid) returns boolean language sql stable security definer set search_path = public, pg_temp
as $$ select p_child = auth.uid() or public.is_guardian_of(p_child) or public.is_teacher_of(p_child) $$;
create function public.my_guardian() returns uuid language sql stable security definer set search_path = public, pg_temp
as $$ select guardian_id from public.children where id = auth.uid() $$;

-- new-user trigger. Children are created ONLY by the create-child edge function via app_metadata
-- (clients cannot set app_metadata). Public sign-ups always become adults.
create function public.handle_new_user() returns trigger language plpgsql security definer set search_path = public, pg_temp
as $$
declare
  v_role text := new.raw_app_meta_data->>'role';
  v_code text; v_try int := 0; v_type text; v_consent text;
begin
  if v_role = 'child' then
    insert into public.profiles(id, role) values (new.id, 'child');
    insert into public.children(id, guardian_id, username, avatar)
      values (new.id, (new.raw_app_meta_data->>'guardian_id')::uuid, new.raw_app_meta_data->>'username',
              coalesce(new.raw_app_meta_data->>'avatar', 'robot'));
    insert into public.child_progress(child_id, level, level_id)
      values (new.id, 1, (select id from public.content_levels where active order by ord limit 1));
    return new;
  end if;
  if lower(coalesce(new.email,'')) like '%@kids.m-bot.invalid' then
    raise exception 'reserved email domain';
  end if;
  v_type := coalesce(new.raw_user_meta_data->>'account_type', 'parent');
  if v_type not in ('parent','teacher') then raise exception 'invalid account_type'; end if;
  v_consent := nullif(new.raw_user_meta_data->>'consent_version', '');
  if v_consent is null then raise exception 'GDPR consent is required'; end if;
  loop
    v_code := (select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', 1 + floor(random()*32)::int, 1), '') from generate_series(1,6));
    exit when not exists (select 1 from public.adults where family_code = v_code);
    v_try := v_try + 1; if v_try > 20 then raise exception 'family code generation failed'; end if;
  end loop;
  insert into public.profiles(id, role) values (new.id, 'adult');
  insert into public.adults(id, account_type, display_name, consent_version, consent_at, family_code)
    values (new.id, v_type, left(new.raw_user_meta_data->>'display_name', 60), v_consent, now(), v_code);
  return new;
end $$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ===================== RLS =====================
alter table public.profiles enable row level security;
alter table public.adults enable row level security;
alter table public.children enable row level security;
alter table public.classrooms enable row level security;
alter table public.classroom_members enable row level security;
alter table public.robots enable row level security;
alter table public.robot_sessions enable row level security;
alter table public.content_levels enable row level security;
alter table public.content_activities enable row level security;
alter table public.content_achievements enable row level security;
alter table public.content_meta enable row level security;
alter table public.child_progress enable row level security;
alter table public.activity_completions enable row level security;
alter table public.achievement_unlocks enable row level security;
alter table public.activity_log enable row level security;
alter table public.saved_programs enable row level security;

-- least privilege: clients get nothing by default
revoke all on all tables in schema public from anon, authenticated;
alter default privileges in schema public revoke all on tables from anon, authenticated;
alter default privileges in schema public revoke all on functions from public, anon, authenticated;

grant select on public.profiles, public.adults, public.children to authenticated;
create policy profiles_self on public.profiles for select to authenticated using (id = auth.uid());
create policy adults_self on public.adults for select to authenticated using (id = auth.uid() or id = public.my_guardian());
grant update (display_name) on public.adults to authenticated;
create policy adults_update_self on public.adults for update to authenticated using (id = auth.uid()) with check (id = auth.uid());
create policy children_read on public.children for select to authenticated using (public.can_view_child(id));
grant update (avatar) on public.children to authenticated;
create policy children_avatar on public.children for update to authenticated
  using (id = auth.uid() or guardian_id = auth.uid()) with check (id = auth.uid() or guardian_id = auth.uid());

-- classrooms (v1.1)
grant select, insert, update, delete on public.classrooms to authenticated;
create policy classrooms_teacher on public.classrooms for all to authenticated
  using (teacher_id = auth.uid())
  with check (teacher_id = auth.uid() and exists (select 1 from public.adults a where a.id = auth.uid() and a.account_type = 'teacher'));
grant select, delete on public.classroom_members to authenticated;
create policy members_read on public.classroom_members for select to authenticated
  using (granted_by = auth.uid() or public.is_guardian_of(child_id)
         or exists (select 1 from public.classrooms c where c.id = classroom_id and c.teacher_id = auth.uid()));
create policy members_revoke on public.classroom_members for delete to authenticated
  using (granted_by = auth.uid() or exists (select 1 from public.classrooms c where c.id = classroom_id and c.teacher_id = auth.uid()));
-- insert only through grant_classroom_access() RPC (guardian consent)

grant select on public.robots to authenticated;
grant update (nickname) on public.robots to authenticated;
create policy robots_read on public.robots for select to authenticated
  using (owner_adult_id = auth.uid() or owner_adult_id = public.my_guardian());
create policy robots_rename on public.robots for update to authenticated
  using (owner_adult_id = auth.uid()) with check (owner_adult_id = auth.uid());
grant select on public.robot_sessions to authenticated;
create policy rs_read on public.robot_sessions for select to authenticated
  using (child_id = auth.uid() or adult_id = auth.uid() or public.is_guardian_of(child_id));

grant select on public.content_levels, public.content_activities, public.content_achievements, public.content_meta to authenticated;
create policy c_levels on public.content_levels for select to authenticated using (true);
create policy c_acts on public.content_activities for select to authenticated using (true);
create policy c_ach on public.content_achievements for select to authenticated using (true);
create policy c_meta on public.content_meta for select to authenticated using (true);

-- progress tables: SELECT only. No INSERT/UPDATE/DELETE grants => xp/level cannot be written by clients.
grant select on public.child_progress, public.activity_completions, public.achievement_unlocks, public.activity_log to authenticated;
create policy cp_read on public.child_progress for select to authenticated using (public.can_view_child(child_id));
create policy ac_read on public.activity_completions for select to authenticated using (public.can_view_child(child_id));
create policy au_read on public.achievement_unlocks for select to authenticated using (public.can_view_child(child_id));
create policy al_read on public.activity_log for select to authenticated using (child_id = auth.uid() or public.is_guardian_of(child_id));

grant select, insert, update, delete on public.saved_programs to authenticated;
create policy sp_read on public.saved_programs for select to authenticated using (child_id = auth.uid() or public.is_guardian_of(child_id));
create policy sp_ins on public.saved_programs for insert to authenticated with check (child_id = auth.uid());
create policy sp_upd on public.saved_programs for update to authenticated using (child_id = auth.uid()) with check (child_id = auth.uid());
create policy sp_del on public.saved_programs for delete to authenticated using (child_id = auth.uid() or public.is_guardian_of(child_id));
