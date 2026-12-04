-- Le compteur « agents » de l'accueil compte les mêmes agents que la page « Agents et clubs » (tous les profils visibles).
CREATE OR REPLACE FUNCTION public.chiffres_accueil()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  with n as (
    select (select count(*) from public.joueurs j where j.id in (select public.ids_joueurs_visibles())) as joueurs,
           (select count(distinct p) from (
              select j.pays_club as p from public.joueurs j where j.id in (select public.ids_joueurs_visibles()) and j.pays_club is not null
              union select j.nationalite from public.joueurs j where j.id in (select public.ids_joueurs_visibles()) and j.nationalite is not null) x) as pays,
           (select count(*) from public.annonces a where public.annonce_publique(a.id)) as annonces,
           (select count(*) from public.agents a where public.profil_public_visible(a.id)) as agents,
           (select count(*) from public.clubs k where public.profil_public_visible(k.id)) as clubs),
  r as (select * from public.reglages_accueil where id = 1)
  select case when r.afficher_chiffres or (r.seuil_joueurs is not null and n.joueurs >= r.seuil_joueurs)
              then jsonb_build_object('joueurs', n.joueurs, 'pays', n.pays, 'annonces', n.annonces,
                                      'agents', n.agents, 'clubs', n.clubs) end
  from n, r
$function$
;

CREATE OR REPLACE FUNCTION public.admin_etat_accueil()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  perform public.exiger_proprietaire();
  return (
    select jsonb_build_object(
      'afficher_chiffres', r.afficher_chiffres, 'seuil_joueurs', r.seuil_joueurs,
      'joueurs', (select count(*) from public.joueurs j where j.id in (select public.ids_joueurs_visibles())),
      'annonces', (select count(*) from public.annonces a where public.annonce_publique(a.id)),
      'agents', (select count(*) from public.agents a where public.profil_public_visible(a.id)),
      'clubs', (select count(*) from public.clubs k where public.profil_public_visible(k.id)),
      'visible', public.chiffres_accueil() is not null)
    from public.reglages_accueil r where r.id = 1);
end $function$
;