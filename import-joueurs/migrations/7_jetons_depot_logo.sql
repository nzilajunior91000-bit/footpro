-- Dépôt d'un logo de club par l'administration technique : jeton à usage unique lié à un chemin précis.
create table if not exists outils.jetons_depot (
  empreinte text primary key,
  chemin text not null check (chemin ~ '^logos-clubs/[0-9a-f-]{36}\.(png|jpg|webp)$'),
  expire_le timestamptz not null
);
revoke all on outils.jetons_depot from public, anon, authenticated;
create or replace function public.consommer_jeton_depot(p_jeton text) returns text
language plpgsql security definer set search_path = public as $$
declare v text;
begin
  delete from outils.jetons_depot
   where empreinte = encode(sha256(convert_to(coalesce(p_jeton, ''), 'UTF8')), 'hex') and expire_le > now()
  returning chemin into v;
  delete from outils.jetons_depot where expire_le < now();
  return v;
end $$;
revoke all on function public.consommer_jeton_depot(text) from public, anon, authenticated;
grant execute on function public.consommer_jeton_depot(text) to service_role;
-- Aussi le logo d'un compte club, rangé dans le dossier du compte.
alter table outils.jetons_depot drop constraint if exists jetons_depot_chemin_check;
alter table outils.jetons_depot add constraint jetons_depot_chemin_check
  check (chemin ~ '^(logos-clubs|[0-9a-f-]{36})/[0-9a-f-]{36}\.(png|jpg|webp)$');
