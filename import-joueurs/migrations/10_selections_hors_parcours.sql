-- Sélections nationales : sorties du parcours, résumées dans joueurs.selections (schéma : site, migration 0127).
-- 1. Sauvegarde des lignes retirées.
create table if not exists outils.carriere_selections_sauvegarde as
  select * from public.joueurs_carriere where false;
insert into outils.carriere_selections_sauvegarde
  select * from public.joueurs_carriere c where c.division = 'Sélection nationale'
     and not exists (select 1 from outils.carriere_selections_sauvegarde s where s.id = c.id);

-- 2. Plus haut niveau atteint par joueur et par pays.
with s as (
  select c.joueur_id,
         trim(regexp_replace(c.club, '(?i) (U[0-9]{2}|Olympique|B|under-23)$', '')) nom,
         c.pays,
         case when c.club ~ ' U[0-9]{2}$' then substring(c.club from 'U[0-9]{2}$')
              when c.club ~* 'under-23$' then 'U23'
              when c.club ~ ' Olympique$' then 'Olympique'
              when c.club ~ ' B$' then 'B'
              else 'A' end niveau
    from public.joueurs_carriere c where c.division = 'Sélection nationale'
), p as (
  select joueur_id, niveau,
         coalesce(pays, case nom when 'Netherlands' then 'NL' when 'Germany' then 'DE' when 'Faroe Islands' then 'FO'
           when 'Irlande' then 'IE' when 'France' then 'FR' when 'North Macedonia' then 'MK' when 'Moldova' then 'MD'
           when 'Estonia' then 'EE' when 'Irlande du Nord' then 'GB' when 'Japan' then 'JP' when 'Senegal' then 'SN'
           when 'Pays de Galles' then 'GB' when 'Israel' then 'IL' when 'Gibraltar' then 'GI' when 'Egypt' then 'EG'
           when 'Austria' then 'AT' when 'Liberia' then 'LR' end) pays,
         case nom when 'Angleterre' then 'eng' when 'Écosse' then 'sco' when 'Pays de Galles' then 'wal'
                  when 'Irlande du Nord' then 'nir' end nation,
         array_position(array['A','B','Olympique','U23','U21','U20','U19','U18','U17','U16','U15'], niveau) rang
    from s
), m as (
  select distinct on (joueur_id, pays, nation) joueur_id, pays, nation, niveau, rang
    from p where pays ~ '^[A-Z]{2}$' and rang is not null
   order by joueur_id, pays, nation, rang
), j as (
  select joueur_id,
         (jsonb_agg(jsonb_strip_nulls(jsonb_build_object('pays', pays, 'nation', nation, 'niveau', niveau)) order by rang, pays)) sel
    from m group by joueur_id
)
update public.joueurs x set selections = (select jsonb_agg(e) from (select e from jsonb_array_elements(j.sel) e limit 6) t)
  from j where x.id = j.joueur_id;

-- 3. Retrait du parcours (les lignes restent dans la sauvegarde).
delete from public.joueurs_carriere c where c.division = 'Sélection nationale'
   and exists (select 1 from outils.carriere_selections_sauvegarde s where s.id = c.id);
