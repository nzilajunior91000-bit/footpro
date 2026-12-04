CREATE OR REPLACE FUNCTION public.admin_liste_api_football()
 RETURNS TABLE(joueur_id uuid, prenom text, nom text, club_actuel text, api_id integer, nom_api text, naissance_api date, nationalite_api text, etat text, quand timestamp with time zone, synchro_le timestamp with time zone, club_api text, lignes integer)
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  perform public.exiger_admin();
  return query
  select l.joueur_id, j.prenom, j.nom, j.club_actuel, l.api_id, l.nom_api, l.naissance_api, l.nationalite_api, l.etat,
         coalesce(l.repondu_le, l.trouve_le), l.synchro_le, l.club_api,
         (select count(*)::int from public.joueurs_stats_api s where s.joueur_id = l.joueur_id)
    from public.api_football_liens l join public.joueurs j on j.id = l.joueur_id join public.comptes c on c.id = l.joueur_id
   where not coalesce(c.demo, false) and j.importe_le is null
   order by case l.etat when 'propose' then 0 when 'confirme' then 1 else 2 end, coalesce(l.repondu_le, l.trouve_le) desc;
end $function$;

CREATE OR REPLACE FUNCTION public.joueurs_api_a_synchroniser(p_jours integer, p_max integer)
 RETURNS TABLE(joueur_id uuid, api_id integer)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select l.joueur_id, l.api_id
    from public.api_football_liens l join public.comptes c on c.id = l.joueur_id
   where l.etat = 'confirme' and not exists (select 1 from public.joueurs ji where ji.id = l.joueur_id and ji.importe_le is not null) and not c.banni and not coalesce(c.demo, false) and public.abonnement_actif(l.joueur_id)
     and (l.synchro_le is null or l.synchro_le < now() - make_interval(days => greatest(p_jours, 0)))
   order by l.synchro_le nulls first limit least(greatest(p_max, 1), 200)
$function$;

CREATE OR REPLACE FUNCTION public.joueurs_matchs_api(p_max integer)
 RETURNS TABLE(joueur_id uuid, api_id integer, prenom text, nom text, club text, pays_club text, division text, equipe_id integer, equipe_nom text, equipe_le timestamp with time zone, matchs_mode text, matchs_depuis date, deja integer[], proposes integer[])
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select l.joueur_id, l.api_id, j.prenom, j.nom, j.club_actuel, j.pays_club, j.division,
         l.equipe_id, l.equipe_nom, l.equipe_le, l.matchs_mode, l.matchs_depuis,
         coalesce(array(select m.match_id from public.api_football_matchs m
                         where m.joueur_id = l.joueur_id and m.date_match > current_date - 400
                           and (not m.joue or m.saison is not null)), '{}'),
         coalesce(array(select q.match_id from public.api_football_matchs_proposes q where q.joueur_id = l.joueur_id), '{}')
    from public.api_football_liens l
    join public.joueurs j on j.id = l.joueur_id
    join public.comptes c on c.id = j.id
   where l.etat = 'confirme' and j.importe_le is null and not c.banni and not coalesce(c.demo, false) and public.abonnement_actif(j.id)
     and nullif(trim(coalesce(j.club_actuel, '')), '') is not null and j.statut is distinct from 'sans_club'
   order by l.matchs_le asc nulls first limit least(greatest(p_max, 1), 200)
$function$;

CREATE OR REPLACE FUNCTION public.joueurs_transferts_api(p_max integer)
 RETURNS TABLE(joueur_id uuid, api_id integer, prenom text, nom text, club text, equipe_id integer, transferts boolean, profil boolean)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select l.joueur_id, l.api_id, j.prenom, j.nom, j.club_actuel, l.equipe_id,
         (l.transferts_le is null or l.transferts_le < now() - interval '3 days'),
         (l.profil_le is null or l.profil_le < now() - interval '30 days')
    from public.api_football_liens l
    join public.joueurs j on j.id = l.joueur_id
    join public.comptes c on c.id = j.id
   where l.etat = 'confirme' and j.importe_le is null and not c.banni and not coalesce(c.demo, false) and public.abonnement_actif(j.id)
     and (l.transferts_le is null or l.transferts_le < now() - interval '3 days'
          or l.profil_le is null or l.profil_le < now() - interval '30 days')
   order by l.transferts_le asc nulls first limit least(greatest(p_max, 1), 200)
$function$;