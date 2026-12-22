-- Gutscheine Five Rivers: Tabellen, Rechte und Funktionen (Präfix gs_).
-- Läuft im Supabase-Projekt der Restaurant-App (pmidqikpxbrkechtjjgr) und nutzt deren
-- nh_restaurants, nh_bk_access, nh_bk_manage und nh_bk_my_name (Migration 025 der App).
begin;

create table public.gs_vouchers (
  id uuid primary key default gen_random_uuid(),
  restaurant_id uuid not null references public.nh_restaurants(id) on delete restrict,
  code text not null unique check (code ~ '^FRV-[A-Z0-9]{4}-[A-Z0-9]{4}$'),
  value numeric not null check (value > 0 and value <= 1000),
  valid_until date not null,
  status text not null default 'active' check (status in ('active','void')),
  buyer_name text,
  buyer_email text,
  recipient_name text,
  recipient_email text,
  message text check (length(message) <= 300),
  photo_path text,
  source text not null default 'online' check (source in ('online','manual','test')),
  stripe_session text,
  created_at timestamptz not null default now(),
  order_id uuid,
  order_idx int
);

create table public.gs_orders (
  id uuid primary key default gen_random_uuid(),
  restaurant_id uuid not null references public.nh_restaurants(id) on delete restrict,
  status text not null default 'pending' check (status in ('pending','paid','failed','expired')),
  amount numeric not null check (amount >= 10 and amount <= 500),
  quantity int not null default 1 check (quantity between 1 and 30),
  buyer_name text not null,
  buyer_email text not null,
  gift boolean not null default false,
  recipient_name text,
  recipient_email text,
  message text check (length(message) <= 300),
  photo_path text,
  stripe_session text unique,
  voucher_id uuid references public.gs_vouchers(id),
  pdf_path text,
  mail_sent_at timestamptz,
  mail_error text,
  created_at timestamptz not null default now(),
  paid_at timestamptz
);
alter table public.gs_vouchers add foreign key (order_id) references public.gs_orders(id);

create table public.gs_redemptions (
  id bigint generated always as identity primary key,
  voucher_id uuid not null references public.gs_vouchers(id) on delete restrict,
  restaurant_id uuid not null references public.nh_restaurants(id) on delete restrict,
  amount numeric not null check (amount > 0),
  by_user uuid,
  by_name text,
  created_at timestamptz not null default now()
);

-- Eingegangene Widerrufe (§ 356a BGB)
create table public.gs_withdrawals (
  id uuid primary key default gen_random_uuid(),
  restaurant_id uuid not null references public.nh_restaurants(id) on delete restrict,
  name text not null,
  email text not null,
  reference text not null,
  order_id uuid references public.gs_orders(id),
  confirmed_mail_at timestamptz,
  created_at timestamptz not null default now()
);

create index gs_vouchers_rid on public.gs_vouchers(restaurant_id, created_at desc);
create index gs_vouchers_stripe_session on public.gs_vouchers(stripe_session);
create unique index gs_vouchers_order_idx on public.gs_vouchers(order_id, order_idx) where order_id is not null;
create index gs_orders_rid on public.gs_orders(restaurant_id, created_at desc);
create index gs_redemptions_v on public.gs_redemptions(voucher_id);
create index gs_redemptions_rid on public.gs_redemptions(restaurant_id, created_at desc);
create index gs_withdrawals_email on public.gs_withdrawals(email, created_at desc);

-- Nur der Chef liest die Tabellen direkt; geschrieben wird nur über Funktionen und Edge Functions.
do $$ declare t text; begin
  foreach t in array array['gs_vouchers','gs_orders','gs_redemptions','gs_withdrawals'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated', t);
    execute format('grant select on public.%I to authenticated', t);
    execute format('grant all on public.%I to service_role', t);
    execute format('create policy %I on public.%I for select to authenticated using (public.nh_bk_manage(restaurant_id))', t || '_manage_read', t);
  end loop;
end $$;

create function public.gs_balance(p_id uuid) returns numeric
language sql stable security definer set search_path to 'public' as $$
  select v.value - coalesce((select sum(amount) from public.gs_redemptions r where r.voucher_id = v.id), 0)
  from public.gs_vouchers v where v.id = p_id
$$;

create function public.gs_view(v public.gs_vouchers) returns json
language sql stable security definer set search_path to 'public' as $$
  select json_build_object(
    'code', v.code, 'value', v.value, 'balance', public.gs_balance(v.id), 'valid_until', v.valid_until,
    'status', v.status, 'created_at', v.created_at,
    'expired', v.valid_until < (now() at time zone 'Europe/Berlin')::date,
    'history', coalesce((select json_agg(json_build_object('at', r.created_at, 'amount', r.amount, 'by', r.by_name) order by r.created_at)
                         from public.gs_redemptions r where r.voucher_id = v.id), '[]'::json))
$$;

create function public.gs_me(p_rid uuid) returns json
language sql stable security definer set search_path to 'public' as $$
  select json_build_object('name', public.nh_bk_my_name(), 'access', public.nh_bk_access(p_rid), 'manage', public.nh_bk_manage(p_rid))
$$;

create function public.gs_lookup(p_code text) returns json
language plpgsql stable security definer set search_path to 'public' as $$
declare v public.gs_vouchers;
begin
  select * into v from public.gs_vouchers where code = upper(trim(p_code));
  if not found then return null; end if;
  if not public.nh_bk_access(v.restaurant_id) then raise exception 'forbidden' using errcode = '42501'; end if;
  return public.gs_view(v);
end $$;

create function public.gs_redeem(p_code text, p_amount numeric) returns json
language plpgsql security definer set search_path to 'public' as $$
declare v public.gs_vouchers; bal numeric; amt numeric := round(coalesce(p_amount, 0), 2);
begin
  select * into v from public.gs_vouchers where code = upper(trim(p_code)) for update;
  if not found then raise exception 'notfound' using errcode = 'P0001'; end if;
  if not public.nh_bk_access(v.restaurant_id) then raise exception 'forbidden' using errcode = '42501'; end if;
  if v.status <> 'active' then raise exception 'void' using errcode = 'P0001'; end if;
  if v.valid_until < (now() at time zone 'Europe/Berlin')::date then raise exception 'expired' using errcode = 'P0001'; end if;
  bal := public.gs_balance(v.id);
  if amt <= 0 then raise exception 'amount' using errcode = 'P0001'; end if;
  if amt > bal then raise exception 'balance' using errcode = 'P0001'; end if;
  insert into public.gs_redemptions (voucher_id, restaurant_id, amount, by_user, by_name)
  values (v.id, v.restaurant_id, amt, auth.uid(), public.nh_bk_my_name());
  return public.gs_view(v);
end $$;

-- Gutschein sperren (nur Chef), z. B. nach Widerruf oder Verlust
create function public.gs_void(p_code text) returns json
language plpgsql security definer set search_path to 'public' as $$
declare v public.gs_vouchers;
begin
  select * into v from public.gs_vouchers where code = upper(trim(p_code)) for update;
  if not found then raise exception 'notfound' using errcode = 'P0001'; end if;
  if not public.nh_bk_manage(v.restaurant_id) then raise exception 'forbidden' using errcode = '42501'; end if;
  update public.gs_vouchers set status = 'void' where id = v.id returning * into v;
  return public.gs_view(v);
end $$;

-- Neuer Code FRV-XXXX-XXXX aus kryptografisch sicheren Zufallsbytes (gen_random_uuid)
create function public.gs_new_code() returns text
language plpgsql security definer set search_path to 'public' as $$
declare a text := 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; c text; b bytea; i int;
begin
  loop
    c := 'FRV-';
    for i in 1..8 loop
      b := uuid_send(gen_random_uuid());
      c := c || substr(a, 1 + ((get_byte(b, 0) * 65536 + get_byte(b, 1) * 256 + get_byte(b, 2)) % length(a)), 1);
      if i = 4 then c := c || '-'; end if;
    end loop;
    exit when not exists (select 1 from public.gs_vouchers where code = c);
  end loop;
  return c;
end $$;

revoke all on function public.gs_balance(uuid), public.gs_view(public.gs_vouchers), public.gs_new_code(),
  public.gs_me(uuid), public.gs_lookup(text), public.gs_redeem(text, numeric), public.gs_void(text) from public, anon, authenticated;
grant execute on function public.gs_balance(uuid), public.gs_view(public.gs_vouchers), public.gs_new_code() to service_role;
grant execute on function public.gs_me(uuid), public.gs_lookup(text), public.gs_redeem(text, numeric), public.gs_void(text) to authenticated, service_role;

-- Fotos und PDFs (nicht öffentlich)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('gs-files', 'gs-files', false, 10485760, array['image/jpeg','image/png','application/pdf'])
on conflict (id) do nothing;

commit;
