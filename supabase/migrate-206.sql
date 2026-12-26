-- Sidekick 206: the monthly report keeps menu prices. A live link WITHOUT prices must not carry them.
-- Run once in Supabase > SQL Editor. It only changes what a share link returns. It changes no data. Running it twice is harmless.
create or replace function public.strip_price(j jsonb) returns jsonb language plpgsql immutable as $$
begin
  if jsonb_typeof(j) = 'object' then
    return coalesce((select jsonb_object_agg(e.k, public.strip_price(e.v)) from jsonb_each(j) as e(k, v) where e.k not in ('price','gprice')), '{}'::jsonb);
  elsif jsonb_typeof(j) = 'array' then
    return coalesce((select jsonb_agg(public.strip_price(t.v) order by t.n) from jsonb_array_elements(j) with ordinality as t(v, n)), '[]'::jsonb);
  end if;
  return j;
end $$;

create or replace function public.shared_chat(p_token text) returns jsonb language sql stable security definer set search_path = public as $$
  with base as (
    select c.assistant_id, c.rev, c.updated_at, l.show_prices,
      public.strip_cost(((c.data->>'json')::jsonb) - array['msgs','undo','pendingText','filePend','countPend','puPend','evDraft','lgDraft','feedback','notes']) as ch
    from public.share_links l join public.chats c on c.assistant_id = l.assistant_id
    where l.token = p_token and not l.revoked)
  select jsonb_build_object('a', assistant_id, 'pr', show_prices, 't', updated_at, 'rev', rev,
    'chat', case when show_prices then ch else public.strip_price(ch) end)
  from base
$$;
revoke all on function public.shared_chat(text) from public;
grant execute on function public.shared_chat(text) to anon, authenticated;
