CREATE OR REPLACE FUNCTION public.rechercher_joueurs(p_texte text DEFAULT NULL::text, p_poste text DEFAULT NULL::text, p_age_min integer DEFAULT NULL::integer, p_age_max integer DEFAULT NULL::integer, p_statut text DEFAULT NULL::text, p_nationalite text DEFAULT NULL::text, p_pays text DEFAULT NULL::text, p_division text DEFAULT NULL::text, p_club text DEFAULT NULL::text, p_pied text DEFAULT NULL::text, p_taille_min integer DEFAULT NULL::integer, p_niveau text DEFAULT NULL::text, p_tri text DEFAULT 'recent'::text, p_limite integer DEFAULT 24, p_decalage integer DEFAULT 0)
 RETURNS TABLE(id uuid, prenom text, nom text, poste text, age integer, club_actuel text, nationalite text, statut statut_joueur, pays_club text, division text, photo_chemin text, total bigint)
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_role text := public.role_lecture();
  v_avance boolean;
  v_texte text := nullif(trim(coalesce(p_texte, '')), '');
  v_monde text := public.monde_demande();
begin
  v_avance := coalesce(v_role in ('agent', 'admin'), false);
  if not v_avance and (p_pied is not null or p_taille_min is not null or p_niveau is not null) then
    raise exception 'recherche_avancee_reservee' using errcode = 'P0001';
  end if;

  return query
  select j.id, j.prenom, j.nom, j.poste,
         date_part('year', age(current_date, c.date_naissance))::int as age,
         j.club_actuel, j.nationalite, j.statut, j.pays_club, j.division, j.photo_chemin,
         count(*) over () as total
  from public.joueurs j
  join public.comptes c on c.id = j.id
  where j.id in (select public.ids_joueurs_visibles()) and (v_monde is null or v_monde = case when j.importe_le is not null or nullif(trim(coalesce(j.transfermarkt_url, '')), '') is not null then 'pro' else 'amateur' end)
    and (v_texte is null or (j.prenom || ' ' || j.nom || ' ' || coalesce(j.club_actuel, '')) ilike '%' || v_texte || '%')
    and (p_poste is null or j.poste = p_poste or j.poste_secondaire = p_poste)
    and (p_age_min is null or c.date_naissance <= (current_date - make_interval(years => p_age_min)))
    and (p_age_max is null or c.date_naissance > (current_date - make_interval(years => p_age_max + 1)))
    and (p_statut is null or j.statut::text = p_statut)
    and (p_nationalite is null or j.nationalite = p_nationalite or j.nationalite_2 = p_nationalite)
    and (p_pays is null or j.pays_club = p_pays)
    and (p_division is null or j.division ilike p_division)
    and (p_club is null or j.club_actuel ilike '%' || p_club || '%')
    and (p_pied is null or j.pied = p_pied or (p_pied <> 'deux' and j.pied = 'deux'))
    and (p_taille_min is null or j.taille_cm >= p_taille_min)
    and (p_niveau is null or j.niveau = p_niveau)
  order by
    case when p_tri = 'nom' then j.nom end asc,
    case when p_tri = 'age' then c.date_naissance end desc,
    (j.importe_le is not null), j.mis_a_jour_le desc
  limit least(greatest(coalesce(p_limite, 24), 1), 60)
  offset greatest(coalesce(p_decalage, 0), 0);
end $function$;
