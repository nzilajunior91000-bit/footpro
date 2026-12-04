-- Les sélections nationales (ajoutées depuis Wikidata, division « Sélection nationale ») ne comptent pas comme « Passé par … ».
create or replace function public.clubs_precedents(p_joueur uuid, p_club_actuel text)
 returns text[] language sql stable security definer set search_path to 'public'
as $function$
  select array_agg(y.nom order by y.annee_debut desc) from (
    select public.club_avec_categorie(k.club, (array_agg(k.division order by k.annee_debut desc))[1]) as nom, max(k.annee_debut) annee_debut
      from public.joueurs_carriere k
     where k.joueur_id = p_joueur and lower(trim(k.club)) is distinct from lower(trim(coalesce(p_club_actuel, '')))
       and k.division is distinct from 'Sélection nationale'
     group by k.club order by 2 desc limit 3) y
$function$;
