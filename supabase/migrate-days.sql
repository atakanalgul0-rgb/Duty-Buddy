-- B2: the cloud keeps one copy per manager per day, 30 days (Settings > Backup > Go back to a day).
-- Run once in Supabase > SQL Editor. It adds one table and one trigger. It changes and deletes no data in "chats". Running it twice is harmless.
-- A day ends at 04:00 Dubai time, like in the app. The copy of a day is made at the first change after that day ended.
create table if not exists public.chat_days (
  assistant_id text not null,
  day date not null,
  data jsonb not null,
  rev bigint not null default 0,
  made_at timestamptz not null default now(),
  primary key (assistant_id, day)
);
alter table public.chat_days enable row level security;
revoke all on public.chat_days from anon, authenticated;
grant select on public.chat_days to authenticated;
drop policy if exists chat_days_owner on public.chat_days;
create policy chat_days_owner on public.chat_days for select to authenticated using (public.is_owner());
create or replace function public.service_day(t timestamptz) returns date language sql immutable as $$
  select ((t at time zone 'Asia/Dubai') - interval '4 hours')::date
$$;
create or replace function public.chat_keep_day() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.data is distinct from old.data and public.service_day(old.updated_at) < public.service_day(now()) then
    insert into public.chat_days (assistant_id, day, data, rev) values (old.assistant_id, public.service_day(old.updated_at), old.data, old.rev)
      on conflict (assistant_id, day) do nothing;
    delete from public.chat_days where day < public.service_day(now()) - 30;
  end if;
  new.updated_at := now(); -- the clock of the server, not of a phone
  return new;
end $$;
drop trigger if exists chat_keep_day_t on public.chats;
create trigger chat_keep_day_t before update on public.chats for each row execute function public.chat_keep_day();
