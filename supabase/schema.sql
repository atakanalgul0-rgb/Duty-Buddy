-- Duty Buddy cloud schema (Supabase). Stock numbers live in chats.data per manager (rule 11: never mixed).
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  phone text unique,
  full_name text not null default '',
  role text not null default 'member' check (role in ('owner','member')),
  approved boolean not null default false,
  created_at timestamptz not null default now()
);
create or replace function public.is_approved() returns boolean language sql stable security definer set search_path = public as $$
  select coalesce((select approved from public.profiles where id = auth.uid()), false)
$$;
create or replace function public.is_owner() returns boolean language sql stable security definer set search_path = public as $$
  select coalesce((select approved and role = 'owner' from public.profiles where id = auth.uid()), false)
$$;
create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path = public as $$
declare first_user boolean;
begin
  select not exists (select 1 from public.profiles) into first_user;
  insert into public.profiles (id, phone, full_name, role, approved)
  values (new.id, new.phone, coalesce(new.raw_user_meta_data->>'full_name', ''), case when first_user then 'owner' else 'member' end, first_user);
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute function public.handle_new_user();

create table if not exists public.chats (
  assistant_id text primary key,
  data jsonb not null default '{}'::jsonb,
  rev bigint not null default 0,
  updated_at timestamptz not null default now(),
  updated_by uuid references auth.users(id)
);
create table if not exists public.changes (
  id bigint generated always as identity primary key,
  assistant_id text not null,
  kind text not null,
  payload jsonb not null default '{}'::jsonb,
  by uuid default auth.uid() references auth.users(id),
  at timestamptz not null default now()
);
create table if not exists public.library (
  code text primary key,
  name text not null default '',
  micros_bottle_name text, micros_bottle_code text,
  micros_glass_name text, micros_glass_code text,
  price numeric,
  updated_at timestamptz not null default now()
);
create table if not exists public.share_links (
  token text primary key default replace(gen_random_uuid()::text, '-', ''),
  assistant_id text not null,
  show_prices boolean not null default true,
  revoked boolean not null default false,
  created_by uuid default auth.uid() references auth.users(id),
  created_at timestamptz not null default now()
);

alter table public.profiles enable row level security;
alter table public.chats enable row level security;
alter table public.changes enable row level security;
alter table public.library enable row level security;
alter table public.share_links enable row level security;

create policy profiles_read on public.profiles for select to authenticated using (id = auth.uid() or public.is_owner());
create policy profiles_owner_update on public.profiles for update to authenticated using (public.is_owner()) with check (public.is_owner());
create policy chats_read on public.chats for select to authenticated using (public.is_approved());
create policy chats_insert on public.chats for insert to authenticated with check (public.is_approved());
create policy chats_update on public.chats for update to authenticated using (public.is_approved()) with check (public.is_approved());
create policy changes_read on public.changes for select to authenticated using (public.is_approved());
create policy changes_insert on public.changes for insert to authenticated with check (public.is_approved() and by = auth.uid());
create policy library_read on public.library for select to authenticated using (public.is_approved());
create policy library_owner_write on public.library for all to authenticated using (public.is_owner()) with check (public.is_owner());
create policy share_owner_all on public.share_links for all to authenticated using (public.is_owner()) with check (public.is_owner());

-- Read-only live view for a share link. Anyone with the token can call it. Only names, codes, quantities, sizes and (optionally) prices. Never cost.
create or replace function public.shared_chat(p_token text) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'a', c.assistant_id, 'pr', l.show_prices, 't', c.updated_at,
    'inv', coalesce((
      select jsonb_agg(jsonb_build_object(
        'code', i->'code', 'name', i->'name', 'qty', i->'qty', 'open', i->'open', 'type', i->'type',
        'menu', i->'menu', 'size', i->'size', 'gml', i->'gml',
        'price', case when l.show_prices then i->'price' else null end,
        'gprice', case when l.show_prices then i->'gprice' else null end))
      from jsonb_array_elements(coalesce(((c.data->>'json')::jsonb)->'inv', c.data->'inv', '[]'::jsonb)) i), '[]'::jsonb))
  from public.share_links l join public.chats c on c.assistant_id = l.assistant_id
  where l.token = p_token and not l.revoked
$$;
revoke all on function public.shared_chat(text) from public;
grant execute on function public.shared_chat(text) to anon, authenticated;

alter publication supabase_realtime add table public.chats, public.changes;

-- Grants for logged-in users (RLS above still decides who sees what). Anonymous users get only the shared_chat function.
grant usage on schema public to authenticated, anon;
grant select, update on public.profiles to authenticated;
grant select, insert, update on public.chats to authenticated;
grant select, insert on public.changes to authenticated;
grant select, insert, update, delete on public.library to authenticated;
grant select, insert, update, delete on public.share_links to authenticated;

-- ===== Sidekick 148 (roles + full read-only link). Same as migrate-148.sql =====
-- Sidekick 148: roles (owner edits, others view) + full read-only link (everything except cost)
alter table public.profiles add column if not exists can_edit boolean not null default false;
update public.profiles set can_edit = true where role = 'owner';

create or replace function public.can_write() returns boolean language sql stable security definer set search_path = public as $$
  select coalesce((select approved and (role = 'owner' or can_edit) from public.profiles where id = auth.uid()), false)
$$;

drop policy if exists chats_insert on public.chats;
drop policy if exists chats_update on public.chats;
create policy chats_insert on public.chats for insert to authenticated with check (public.can_write());
create policy chats_update on public.chats for update to authenticated using (public.can_write()) with check (public.can_write());
drop policy if exists changes_insert on public.changes;
create policy changes_insert on public.changes for insert to authenticated with check (public.can_write() and by = auth.uid());

create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path = public as $$
declare first_user boolean;
begin
  select not exists (select 1 from public.profiles) into first_user;
  insert into public.profiles (id, phone, full_name, role, approved, can_edit)
  values (new.id, new.phone, coalesce(new.raw_user_meta_data->>'full_name', ''), case when first_user then 'owner' else 'member' end, first_user, first_user);
  return new;
end $$;

-- removes every key that has "cost" in its name (and cx), at any depth
create or replace function public.strip_cost(j jsonb) returns jsonb language plpgsql immutable as $$
begin
  if jsonb_typeof(j) = 'object' then
    return coalesce((select jsonb_object_agg(e.k, public.strip_cost(e.v)) from jsonb_each(j) as e(k, v) where e.k !~* 'cost' and e.k <> 'cx'), '{}'::jsonb);
  elsif jsonb_typeof(j) = 'array' then
    return coalesce((select jsonb_agg(public.strip_cost(t.v) order by t.n) from jsonb_array_elements(j) with ordinality as t(v, n)), '[]'::jsonb);
  end if;
  return j;
end $$;

-- Read-only live view of one manager: the whole chat data except cost, chat messages and drafts.
create or replace function public.shared_chat(p_token text) returns jsonb language sql stable security definer set search_path = public as $$
  with base as (
    select c.assistant_id, c.rev, c.updated_at, l.show_prices,
      public.strip_cost(((c.data->>'json')::jsonb) - array['msgs','undo','pendingText','filePend','countPend','puPend','evDraft','lgDraft','feedback','notes']) as ch
    from public.share_links l join public.chats c on c.assistant_id = l.assistant_id
    where l.token = p_token and not l.revoked)
  select jsonb_build_object('a', assistant_id, 'pr', show_prices, 't', updated_at, 'rev', rev,
    'chat', case when show_prices then ch else jsonb_set(ch, '{inv}', coalesce((select jsonb_agg(i - 'price' - 'gprice') from jsonb_array_elements(coalesce(ch->'inv','[]'::jsonb)) i), '[]'::jsonb)) end)
  from base
$$;
revoke all on function public.shared_chat(text) from public;
grant execute on function public.shared_chat(text) to anon, authenticated;

-- tiny "did it change?" check so a viewer does not download the whole chat every time
create or replace function public.shared_rev(p_token text) returns bigint language sql stable security definer set search_path = public as $$
  select c.rev from public.share_links l join public.chats c on c.assistant_id = l.assistant_id where l.token = p_token and not l.revoked
$$;
revoke all on function public.shared_rev(text) from public;
grant execute on function public.shared_rev(text) to anon, authenticated;
-- Sidekick 153: change requests (rule 16). Run once in the Supabase SQL editor.
create table if not exists public.requests (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  by uuid not null default auth.uid() references auth.users(id) on delete cascade,
  by_name text not null default '',
  manager text not null check (char_length(manager) between 1 and 40),
  text text not null check (char_length(text) between 1 and 500),
  summary text not null default '' check (char_length(summary) <= 600),
  status text not null default 'pending' check (status in ('pending','approved','rejected','later')),
  decided_at timestamptz,
  decided_by uuid references auth.users(id)
);
create index if not exists requests_created_idx on public.requests (created_at desc);
alter table public.requests enable row level security;
drop policy if exists requests_insert on public.requests;
drop policy if exists requests_read on public.requests;
drop policy if exists requests_owner_update on public.requests;
create policy requests_insert on public.requests for insert to authenticated with check (public.is_approved() and by = auth.uid() and status = 'pending');
create policy requests_read on public.requests for select to authenticated using (public.is_owner() or by = auth.uid());
create policy requests_owner_update on public.requests for update to authenticated using (public.is_owner()) with check (public.is_owner());
create or replace function public.requests_guard() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.requests where by = new.by and status = 'pending') >= 30 then
    raise exception 'too many waiting requests';
  end if;
  return new;
end $$;
drop trigger if exists requests_guard_t on public.requests;
create trigger requests_guard_t before insert on public.requests for each row execute function public.requests_guard();
create or replace function public.requests_prune() returns trigger language plpgsql security definer set search_path = public as $$
begin
  delete from public.requests where id in (select id from public.requests order by created_at desc offset 500);
  return null;
end $$;
drop trigger if exists requests_prune_t on public.requests;
create trigger requests_prune_t after insert on public.requests for each statement execute function public.requests_prune();
