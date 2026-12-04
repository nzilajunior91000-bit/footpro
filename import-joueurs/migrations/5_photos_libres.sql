-- Photos libres (Wikimedia Commons) posées sur les fiches importées, avec le crédit exigé par la licence.
create table if not exists public.photos_credits (
  joueur_id uuid primary key references public.joueurs(id) on delete cascade,
  chemin text not null,               -- photo_chemin posé ; le crédit ne s'affiche que tant que c'est toujours cette photo
  auteur text not null,
  licence text not null,
  licence_url text,
  source_url text not null,           -- page du fichier sur Commons
  pose_le timestamptz not null default now()
);
alter table public.photos_credits enable row level security;
drop policy if exists photos_credits_lecture on public.photos_credits;
create policy photos_credits_lecture on public.photos_credits for select using (true);

create or replace function public.credit_photo(p_joueur uuid) returns text
language sql stable security definer set search_path = public as $$
  select 'Photo : ' || left(c.auteur, 45) || ', ' || c.licence || ', Wikimedia Commons.'
    from public.photos_credits c join public.joueurs j on j.id = c.joueur_id and j.photo_chemin = c.chemin
   where c.joueur_id = p_joueur
$$;

create or replace function public.rafraichir_presentation(p_joueur uuid)
 returns boolean language plpgsql security definer set search_path to 'public'
as $function$
declare v_texte text; v_actuelle text; v_auto boolean; v_credit text;
begin
  select bio, bio_auto into v_actuelle, v_auto from public.joueurs where id = p_joueur for update;
  if not found or (nullif(trim(coalesce(v_actuelle, '')), '') is not null and not v_auto) then return false; end if;
  v_texte := public.generer_presentation(p_joueur);
  v_credit := public.credit_photo(p_joueur);
  if v_credit is not null then
    -- la présentation est limitée à 300 caractères : on retire les dernières phrases pour laisser la place au crédit
    while v_texte is not null and length(v_texte || ' ' || v_credit) > 300 and v_texte ~ '\. [^.]*\.$' loop
      v_texte := regexp_replace(v_texte, ' [^.]*\.$', '');
    end loop;
    v_texte := left(trim(coalesce(v_texte, '') || ' ' || v_credit), 300);
  end if;
  if v_texte is null or v_texte is not distinct from v_actuelle then return false; end if;
  perform set_config('footpro.redaction_auto', 'oui', true);
  update public.joueurs set bio = v_texte, bio_auto = true where id = p_joueur;
  perform set_config('footpro.redaction_auto', '', true);
  return true;
end $function$;
