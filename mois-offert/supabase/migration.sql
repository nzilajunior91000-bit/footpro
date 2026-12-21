-- Mois offert : réserve de codes Stripe à usage unique, un par adresse e-mail.

create table if not exists public.mois_offert_codes (
  code          text primary key,          -- ex. MOIS-7K2QX (le code que tape la personne)
  stripe_id     text not null unique,      -- promo_... dans Stripe
  email         text unique,               -- null tant que le code n'est pas attribué
  attribue_le   timestamptz,
  dernier_envoi timestamptz,
  nb_envois     int not null default 0,
  cree_le       timestamptz not null default now()
);

create table if not exists public.mois_offert_demandes (
  id      bigint generated always as identity primary key,
  ip      text not null,
  cree_le timestamptz not null default now()
);
create index if not exists mois_offert_demandes_ip_idx on public.mois_offert_demandes (ip, cree_le);

-- Personne ne lit ces tables depuis le navigateur : seule la fonction (clé service) y accède.
alter table public.mois_offert_codes    enable row level security;
alter table public.mois_offert_demandes enable row level security;
revoke all on public.mois_offert_codes, public.mois_offert_demandes from anon, authenticated;

-- Donne à un e-mail son code (le même s'il en a déjà un), en une seule opération atomique.
-- Retour : code, nouveau (true = premier envoi), renvoi_autorise (false = renvoi trop récent).
create or replace function public.attribuer_mois_offert(p_email text)
returns table (code text, nouveau boolean, renvoi_autorise boolean)
language plpgsql
security definer
set search_path = public
as $$
declare
  v record;
begin
  -- Déjà un code pour cet e-mail ?
  select c.* into v from mois_offert_codes c where c.email = p_email for update;
  if found then
    if v.dernier_envoi > now() - interval '10 minutes' or v.nb_envois >= 5 then
      return query select v.code, false, false;
    else
      update mois_offert_codes set dernier_envoi = now(), nb_envois = nb_envois + 1 where mois_offert_codes.code = v.code;
      return query select v.code, false, true;
    end if;
    return;
  end if;

  -- Sinon on prend un code libre de la réserve.
  select c.* into v from mois_offert_codes c
   where c.email is null
   order by c.cree_le, c.code
   limit 1
   for update skip locked;
  if not found then
    return; -- réserve vide
  end if;

  update mois_offert_codes
     set email = p_email, attribue_le = now(), dernier_envoi = now(), nb_envois = 1
   where mois_offert_codes.code = v.code;
  return query select v.code, true, true;
exception when unique_violation then
  -- Deux demandes simultanées pour le même e-mail : on renvoie celui déjà attribué.
  return query select c.code, false, false from mois_offert_codes c where c.email = p_email;
end;
$$;

revoke all on function public.attribuer_mois_offert(text) from public, anon, authenticated;
grant execute on function public.attribuer_mois_offert(text) to service_role;

-- Vue pratique pour suivre la réserve depuis le tableau de bord.
create or replace view public.mois_offert_suivi with (security_invoker = true) as
select count(*) filter (where email is null)     as codes_libres,
       count(*) filter (where email is not null) as codes_donnes,
       max(attribue_le)                          as dernier_don
from public.mois_offert_codes;
revoke all on public.mois_offert_suivi from anon, authenticated;
