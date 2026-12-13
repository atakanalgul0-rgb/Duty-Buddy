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
