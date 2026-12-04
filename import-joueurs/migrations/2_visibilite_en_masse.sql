create or replace function public.ids_joueurs_visibles()
 returns setof uuid language sql stable security definer set search_path to 'public'
as $function$
  -- Même règle que joueur_visible(), calculée en une fois pour toutes les fiches (listes, compteurs).
  select j.id from public.joueurs j join public.comptes c on c.id = j.id
   where not j.en_pause and not j.masque_admin and not c.banni and not c.demo
     and not exists (select 1 from public.demandes_pieces s where s.compte_id = j.id)
     and (c.acces_offert or public.abonnement_actif(j.id))
$function$;
revoke all on function public.ids_joueurs_visibles() from public, anon, authenticated;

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
  where j.id in (select public.ids_joueurs_visibles()) and public.dans_monde(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end))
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

CREATE OR REPLACE FUNCTION public.compter_mondes()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object(
    'pro', count(*) filter (where public.monde_joueur(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end)) = 'pro'),
    'amateur', count(*) filter (where public.monde_joueur(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end)) = 'amateur'))
  from public.joueurs j where j.id in (select public.ids_joueurs_visibles())
$function$;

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
           (select count(*) from public.agents a where public.profil_public_visible(a.id) and public.abonnement_actif(a.id)) as agents,
           (select count(*) from public.clubs k where public.profil_public_visible(k.id)) as clubs),
  r as (select * from public.reglages_accueil where id = 1)
  select case when r.afficher_chiffres or (r.seuil_joueurs is not null and n.joueurs >= r.seuil_joueurs)
              then jsonb_build_object('joueurs', n.joueurs, 'pays', n.pays, 'annonces', n.annonces,
                                      'agents', n.agents, 'clubs', n.clubs) end
  from n, r
$function$;

CREATE OR REPLACE FUNCTION public.tableau_marche()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if not public.est_agent_actif() then
    raise exception 'refuse_role' using errcode = 'P0001';
  end if;
  return jsonb_build_object(
    'visibles', (select count(*) from public.joueurs j where j.id in (select public.ids_joueurs_visibles())),
    'disponibles', (select count(*) from public.joueurs j where j.id in (select public.ids_joueurs_visibles()) and j.statut in ('sans_club', 'fin_contrat')),
    'nouveaux_7j', (select count(*) from public.joueurs j where j.id in (select public.ids_joueurs_visibles()) and j.cree_le > now() - interval '7 days'),
    'annonces_ouvertes', (select count(*) from public.annonces a where public.annonce_publique(a.id)),
    'disponibles_par_poste', coalesce((select jsonb_object_agg(poste, n) from (
        select coalesce(j.poste, '?') poste, count(*) n from public.joueurs j
        where j.id in (select public.ids_joueurs_visibles()) and j.statut in ('sans_club', 'fin_contrat') group by 1) x), '{}'),
    'disponibles_par_pays', coalesce((select jsonb_agg(jsonb_build_object('pays', pays, 'n', n) order by n desc) from (
        select j.pays_club pays, count(*) n from public.joueurs j
        where j.id in (select public.ids_joueurs_visibles()) and j.statut in ('sans_club', 'fin_contrat') and j.pays_club is not null
        group by 1 order by 2 desc limit 15) x), '[]'),
    'postes_recherches', coalesce((select jsonb_object_agg(p, n) from (
        select p, count(*) n from public.annonces a cross join lateral unnest(a.postes) p
        where public.annonce_publique(a.id) and a.cree_le > now() - interval '60 days' group by 1) x), '{}'),
    'rising_par_confederation', coalesce((select jsonb_object_agg(coalesce(confederation, '?'), n) from (
        select s.confederation, count(*) n from public.scores_contexte() s
        where s.info ->> 'niveau' in ('rising', 'selected', 'elite') group by 1) x), '{}'));
end $function$;

CREATE OR REPLACE FUNCTION public.suggerer_joueurs(p_texte text, p_max integer DEFAULT 8)
 RETURNS TABLE(id uuid, prenom text, nom text, poste text, club_actuel text, photo_chemin text)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  -- Les caractères « % » et « _ » (jokers de la recherche) sont retirés : ils ne doivent pas tout faire remonter.
  with q as (select trim(replace(replace(public.sans_accents(coalesce(p_texte, '')), '%', ''), '_', '')) as t)
  select j.id, j.prenom, j.nom, j.poste, j.club_actuel, j.photo_chemin
    from public.joueurs j, q
   where length(q.t) between 1 and 40
     and j.id in (select public.ids_joueurs_visibles()) and not j.visibilite_suspendue
     and public.sans_accents(j.prenom || ' ' || j.nom || ' ' || coalesce(j.club_actuel, '')) like '%' || q.t || '%'
   order by
     -- d'abord ceux dont le nom ou le prénom COMMENCE par les lettres tapées, puis les autres
     case when public.sans_accents(j.nom) like q.t || '%' then 0
          when public.sans_accents(j.prenom) like q.t || '%' then 1
          when public.sans_accents(j.prenom || ' ' || j.nom) like '%' || q.t || '%' then 2
          else 3 end,
     j.nom, j.prenom, j.id
   limit least(greatest(coalesce(p_max, 8), 1), 12)
$function$;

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
      'agents', (select count(*) from public.agents a where public.profil_public_visible(a.id) and public.abonnement_actif(a.id)),
      'clubs', (select count(*) from public.clubs k where public.profil_public_visible(k.id)),
      'visible', public.chiffres_accueil() is not null)
    from public.reglages_accueil r where r.id = 1);
end $function$;