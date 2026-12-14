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
