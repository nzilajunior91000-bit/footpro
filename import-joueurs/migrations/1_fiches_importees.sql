alter table public.joueurs add column if not exists importe_le timestamptz, add column if not exists api_football_id integer;

create unique index if not exists joueurs_api_football_id_key on public.joueurs (api_football_id) where api_football_id is not null;

create index if not exists joueurs_importe_idx on public.joueurs ((importe_le is not null));

comment on column public.joueurs.importe_le is 'Fiche importée par FootPro (API-Football), non revendiquée par le joueur. Exclue des automatismes et classée après les inscrits.';

CREATE OR REPLACE FUNCTION public.compter_mondes()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object(
    'pro', count(*) filter (where public.monde_joueur(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end)) = 'pro'),
    'amateur', count(*) filter (where public.monde_joueur(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end)) = 'amateur'))
  from public.joueurs j where public.joueur_visible(j.id)
$function$;

CREATE OR REPLACE FUNCTION public.joueurs_a_decouvrir(p_categorie text, p_famille text DEFAULT NULL::text, p_max integer DEFAULT 12, p_jour date DEFAULT CURRENT_DATE)
 RETURNS TABLE(id uuid, prenom text, nom text, poste text, age integer, club_actuel text, nationalite text, statut statut_joueur, pays_club text, division text, photo_chemin text)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  with params as (select least(greatest(coalesce(p_max, 12), 1), 500) as m, (coalesce(p_jour, current_date) - date '2026-01-01') as jour),
  eligibles as (
    select j.id, (row_number() over (order by md5(j.id::text), j.id) - 1)::int as rang, count(*) over ()::int as n
      from public.joueurs j
     where p_categorie in ('decouvrir', 'disponibles')
       and public.joueur_visible(j.id) and not j.visibilite_suspendue and public.dans_monde(j.transfermarkt_url) and j.importe_le is null
       and (p_famille is null or public.famille_poste(j.poste) = p_famille)
       and (p_categorie <> 'disponibles' or j.statut in ('sans_club', 'fin_contrat'))
  ),
  du_jour as (
    -- Fenêtre de m joueurs qui avance de m places chaque jour (tout le monde quand il y a moins de m joueurs).
    select e.id from eligibles e, params p
     where e.n <= p.m or ((e.rang - (p.jour * p.m) % e.n) + e.n) % e.n < p.m
  )
  select j.id, j.prenom, j.nom, j.poste, date_part('year', age(current_date, c.date_naissance))::int,
         j.club_actuel, j.nationalite, j.statut, j.pays_club, j.division, j.photo_chemin
    from du_jour d join public.joueurs j on j.id = d.id join public.comptes c on c.id = j.id
   order by (j.photo_chemin is null),
            (select count(*) from public.visites_fiche v where v.joueur_id = j.id and v.cree_le > now() - interval '30 days'),
            md5(j.id::text || coalesce(p_jour, current_date)::text)
$function$;

CREATE OR REPLACE FUNCTION public.joueurs_a_relier_api(p_max integer)
 RETURNS TABLE(id uuid, prenom text, nom text, naissance date, club text)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select j.id, j.prenom, j.nom, c.date_naissance, j.club_actuel
    from public.joueurs j join public.comptes c on c.id = j.id
   where j.importe_le is null and not c.banni and not coalesce(c.demo, false) and public.abonnement_actif(j.id)
     and char_length(trim(coalesce(j.nom, ''))) >= 3
     and not exists (select 1 from public.api_football_liens l where l.joueur_id = j.id)
     and not exists (select 1 from public.api_football_essais e where e.joueur_id = j.id
                      and (e.essais >= 4 or e.dernier_le > now() - interval '7 days'))
   order by c.cree_le desc limit least(greatest(p_max, 1), 100)
$function$;

CREATE OR REPLACE FUNCTION public.joueurs_sans_lien_tm(p_jours integer, p_max integer)
 RETURNS TABLE(id uuid, prenom text, nom text)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select j.id, j.prenom, j.nom from public.joueurs j join public.comptes c on c.id = j.id
   where j.importe_le is null and j.transfermarkt_url is null and not c.banni and not coalesce(c.demo, false)
     and public.abonnement_actif(j.id)
     and not exists (select 1 from public.transfermarkt_questionnaire q where q.joueur_id = j.id and q.reponse = 'aucun')
     and not exists (select 1 from public.transfermarkt_suggestions s where s.joueur_id = j.id)
     and not exists (select 1 from public.transfermarkt_essais e where e.joueur_id = j.id
                      and (e.essais >= 2 or e.dernier_le > now() - interval '20 hours'))
     and (p_jours is null or c.cree_le > now() - make_interval(days => p_jours))
   order by c.cree_le desc limit least(greatest(p_max, 1), 100)
$function$;

CREATE OR REPLACE FUNCTION public.nouveaux_joueurs(p_jours integer DEFAULT 7)
 RETURNS TABLE(id uuid, prenom text, nom text, poste text, age integer, club_actuel text, nationalite text, statut statut_joueur, pays_club text, division text, photo_chemin text, inscrit_le timestamp with time zone)
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if not public.est_agent_actif() then
    raise exception 'refuse_role' using errcode = 'P0001';
  end if;
  return query
  select j.id, j.prenom, j.nom, j.poste, date_part('year', age(current_date, c.date_naissance))::int,
         j.club_actuel, j.nationalite, j.statut, j.pays_club, j.division, j.photo_chemin, j.cree_le
  from public.joueurs j join public.comptes c on c.id = j.id
  where j.importe_le is null and public.joueur_visible(j.id) and j.cree_le > now() - make_interval(days => least(greatest(coalesce(p_jours, 7), 1), 90))
  order by j.cree_le desc
  limit 60;
end $function$;

CREATE OR REPLACE FUNCTION public.preparer_rapports_visibilite(p_forcer boolean DEFAULT false)
 RETURNS TABLE(compte_id uuid, email text, langue text, prenom text, vues integer, agents integer, clubs integer, favoris integer, pays text[], envoyer_email boolean)
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
#variable_conflict use_column
declare v_semaine date := date_trunc('week', now() at time zone 'utc')::date;
begin
  if extract(isodow from now() at time zone 'utc') <> 1 and not coalesce(p_forcer, false) then return; end if;
  return query
  with joueurs_vis as (
    select j.id, j.prenom from public.joueurs j where j.importe_le is null and public.joueur_visible(j.id)
  ), stats as (
    select jv.id, jv.prenom,
      (select count(*) from public.visites_fiche v where v.joueur_id = jv.id and v.cree_le > now() - interval '7 days'
         and v.role_visiteur in ('agent', 'agent_inactif', 'club'))::int as vues,
      (select count(distinct v.visiteur_id) from public.visites_fiche v where v.joueur_id = jv.id and v.cree_le > now() - interval '7 days'
         and v.role_visiteur in ('agent', 'agent_inactif'))::int as agents,
      (select count(distinct v.visiteur_id) from public.visites_fiche v where v.joueur_id = jv.id and v.cree_le > now() - interval '7 days'
         and v.role_visiteur = 'club')::int as clubs,
      (select count(*) from public.favoris f where f.joueur_id = jv.id and f.cree_le > now() - interval '7 days')::int as favoris,
      array(select p from (
         select coalesce(a.pays, k.pays) as p, count(*) n
         from public.visites_fiche v
         left join public.agents a on a.id = v.visiteur_id
         left join public.clubs k on k.id = v.visiteur_id
         where v.joueur_id = jv.id and v.cree_le > now() - interval '7 days' and v.role_visiteur in ('agent', 'agent_inactif', 'club')
           and coalesce(a.pays, k.pays) ~ '^[A-Z]{2}$'
         group by 1 order by 2 desc, 1 limit 3) x) as pays
    from joueurs_vis jv
  ), nouveaux as (
    insert into public.rapports_visibilite as r (compte_id, semaine, vues, agents, clubs, favoris)
    select s.id, v_semaine, s.vues, s.agents, s.clubs, s.favoris from stats s
    on conflict (compte_id, semaine) do nothing
    returning r.compte_id
  ), notifs as (
    insert into public.notifications (compte_id, type, lien, donnees)
    select s.id, 'rapport_visibilite', '/espace',
           jsonb_build_object('vues', s.vues, 'agents', s.agents, 'clubs', s.clubs, 'favoris', s.favoris, 'pays', to_jsonb(s.pays))
    from stats s join nouveaux n on n.compte_id = s.id
    returning 1
  )
  select s.id, c.email, c.langue, s.prenom, s.vues, s.agents, s.clubs, s.favoris, s.pays,
         (c.rapport_email and s.vues > 0)
  from stats s join nouveaux n on n.compte_id = s.id join public.comptes c on c.id = s.id
  where (select count(*) from notifs) >= 0;
end $function$;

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
  where public.joueur_visible(j.id) and public.dans_monde(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end))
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

CREATE OR REPLACE FUNCTION public.scores_visibilite()
 RETURNS TABLE(joueur_id uuid, info jsonb)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select j.id, public.rising_score(j.id)
  from public.joueurs j
  where public.joueur_visible(j.id)
    and public.dans_monde(coalesce(j.transfermarkt_url, case when j.importe_le is not null then 'api-football' end))
    and exists (select 1 from public.performances p, public.reglages_visibilite r
                where p.joueur_id = j.id and p.statut = 'valide' and p.date_match > current_date - r.fenetre_jours)
$function$;