-- Clubs : plus de pièce d'identité à l'inscription ; accès complet aux fiches et vidéos (coordonnées toujours sur demande).

CREATE OR REPLACE FUNCTION public.creer_compte_a_l_inscription()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  v_role text := m ->> 'role';
  v_naissance date;
  v_pays text := nullif(upper(trim(coalesce(m ->> 'pays', ''))), '');
  v_langue text := lower(trim(coalesce(m ->> 'langue', '')));
  v_prenom text := nullif(trim(coalesce(m ->> 'prenom', '')), '');
  v_nom text := nullif(trim(coalesce(m ->> 'nom', '')), '');
  v_nom_club text := nullif(trim(coalesce(m ->> 'nom_club', '')), '');
  v_cgu boolean := lower(coalesce(m ->> 'cgu', '')) = 'true';
  v_cgu_version text := nullif(trim(coalesce(m ->> 'cgu_version', '')), '');
  v_consent boolean := lower(coalesce(m ->> 'consentement', '')) = 'true';
  v_consent_version text := nullif(trim(coalesce(m ->> 'consentement_version', '')), '');
  v_agence text := nullif(trim(coalesce(m ->> 'agence', '')), '');
  v_piece text := nullif(trim(coalesce(m ->> 'piece_identite', '')), '');
  v_piece_type text := nullif(trim(coalesce(m ->> 'piece_identite_type', '')), '');
  v_invitation uuid;
  v_licence text := nullif(trim(coalesce(m ->> 'numero_licence', '')), '');
begin
  -- Compte agent « géré par FOOTPRO » (0069) : créé UNIQUEMENT par le propriétaire depuis la base (app_metadata,
  -- que personne ne peut écrire en s'inscrivant), sans vraie adresse e-mail : personne ne peut s'y connecter.
  -- Majeur obligatoire comme tout le monde ; pas de pièce ni de CGU tant que l'agent n'a pas repris son compte.
  if coalesce(new.raw_app_meta_data ->> 'footpro_gere', '') = 'oui' then
    if v_role is null or v_role not in ('agent', 'joueur', 'club') then
      raise exception 'role_invalide' using errcode = 'P0001';
    end if;
    -- Club géré (0083) : le club n'est pas une personne : ni date de naissance ni prénom/nom.
    if v_role = 'club' then
      if v_nom_club is null or length(v_nom_club) > 120 then raise exception 'nom_requis' using errcode = 'P0001'; end if;
      if v_pays is not null and v_pays !~ '^[A-Z]{2}$' then raise exception 'pays_invalide' using errcode = 'P0001'; end if;
      if v_langue !~ '^[a-z]{2}$' then v_langue := 'fr'; end if;
      insert into public.comptes (id, email, role, pays, langue, gere_par_footpro)
      values (new.id, lower(new.email), 'club', v_pays, v_langue, true);
      insert into public.clubs (id, nom_club, pays, ville, division)
      values (new.id, v_nom_club, v_pays, nullif(trim(coalesce(m ->> 'ville', '')), ''), nullif(trim(coalesce(m ->> 'division', '')), ''));
      return new;
    end if;
    if v_prenom is null or v_nom is null or length(v_prenom) > 80 or length(v_nom) > 80 then
      raise exception 'nom_requis' using errcode = 'P0001';
    end if;
    if v_role = 'agent' and (v_agence is null or length(v_agence) > 120) then
      raise exception 'agence_requise' using errcode = 'P0001';
    end if;
    begin
      v_naissance := (m ->> 'date_naissance')::date;
    exception when others then
      raise exception 'date_naissance_invalide' using errcode = 'P0001';
    end;
    if v_naissance is null or v_naissance < date '1900-01-01' then
      raise exception 'date_naissance_invalide' using errcode = 'P0001';
    end if;
    if v_naissance > (current_date - interval '18 years') then
      raise exception 'mineur_refuse' using errcode = 'P0001';
    end if;
    if v_pays is not null and v_pays !~ '^[A-Z]{2}$' then
      raise exception 'pays_invalide' using errcode = 'P0001';
    end if;
    if v_langue !~ '^[a-z]{2}$' then v_langue := 'fr'; end if;
    if v_role = 'joueur' then
      -- Joueur ami du propriétaire (0080) : accès offert à vie, fiche remplie par l'équipe.
      insert into public.comptes (id, email, role, date_naissance, pays, langue, gere_par_footpro, acces_offert)
      values (new.id, lower(new.email), 'joueur', v_naissance, v_pays, v_langue, true,
              coalesce(new.raw_app_meta_data ->> 'footpro_acces_offert', '') = 'oui');
      insert into public.joueurs (id, prenom, nom, nationalite) values (new.id, v_prenom, v_nom, v_pays);
      return new;
    end if;
    insert into public.comptes (id, email, role, date_naissance, pays, langue, gere_par_footpro)
    values (new.id, lower(new.email), 'agent', v_naissance, v_pays, v_langue, true);
    insert into public.agents (id, prenom, nom, pays, agence, numero_licence)
    values (new.id, v_prenom, v_nom, v_pays, v_agence, v_licence);
    return new;
  end if;
  -- Compte « équipe » (employé de la console) : créé uniquement par le serveur, sur ordre du propriétaire.
  -- Le vrai service de connexion n'écrit app_metadata qu'APRÈS la création : on s'appuie donc sur une
  -- invitation déposée juste avant par le serveur (table sans aucun accès depuis le navigateur), consommée ici.
  if v_role = 'equipe' or coalesce(new.raw_app_meta_data ->> 'footpro_equipe', '') = 'oui' then
    if coalesce(new.raw_app_meta_data ->> 'footpro_equipe', '') <> 'oui' then
      delete from public.invitations_equipe
       where email = lower(new.email) and expire_le > now()
      returning id into v_invitation;
      if v_invitation is null then
        raise exception 'role_invalide' using errcode = 'P0001';
      end if;
    end if;
    begin
      v_naissance := (m ->> 'date_naissance')::date;
    exception when others then
      raise exception 'date_naissance_invalide' using errcode = 'P0001';
    end;
    if v_naissance is null or v_naissance > (current_date - interval '18 years') then
      raise exception 'mineur_refuse' using errcode = 'P0001';  -- majeurs uniquement, employés compris
    end if;
    insert into public.comptes (id, email, role, langue, date_naissance) values (new.id, lower(new.email), 'equipe', 'fr', v_naissance);
    insert into public.equipe (id, prenom, nom) values (new.id, coalesce(v_prenom, 'Équipe'), coalesce(v_nom, ''));
    return new;
  end if;
  if v_role is null or v_role not in ('joueur', 'agent', 'club') then
    raise exception 'role_invalide' using errcode = 'P0001';
  end if;

  begin
    v_naissance := (m ->> 'date_naissance')::date;
  exception when others then
    raise exception 'date_naissance_invalide' using errcode = 'P0001';
  end;
  if v_naissance is null or v_naissance < date '1900-01-01' then
    raise exception 'date_naissance_invalide' using errcode = 'P0001';
  end if;

  -- 18 ans révolus, calculés sur la date du serveur (UTC).
  if v_naissance > (current_date - interval '18 years') then
    raise exception 'mineur_refuse' using errcode = 'P0001';
  end if;

  if not v_cgu or v_cgu_version is null then
    raise exception 'cgu_requises' using errcode = 'P0001';
  end if;

  if v_role = 'joueur' and (not v_consent or v_consent_version is null) then
    raise exception 'consentement_requis' using errcode = 'P0001';
  end if;

  if v_role in ('joueur', 'agent')
     and (v_prenom is null or v_nom is null or length(v_prenom) > 80 or length(v_nom) > 80) then
    raise exception 'nom_requis' using errcode = 'P0001';
  end if;
  if v_role = 'club' and (v_nom_club is null or length(v_nom_club) > 120) then
    raise exception 'nom_requis' using errcode = 'P0001';
  end if;

  -- Agent : nom de l'agence obligatoire.
  if v_role = 'agent' and (v_agence is null or length(v_agence) > 120) then
    raise exception 'agence_requise' using errcode = 'P0001';
  end if;
  -- Agent : numéro de licence demandé à l'inscription (contrôlé ensuite à la main par le propriétaire, 0062).
  if v_role = 'agent' and v_licence is not null and length(v_licence) > 40 then
    raise exception 'licence_invalide' using errcode = 'P0001';
  end if;

  -- TOUS les rôles (migration 0023) : une preuve d'identité obligatoire. Le fichier doit être réellement
  -- déposé par le serveur dans le coffre privé « identites » et ne pas déjà servir à un autre compte :
  -- un appel direct à l'API avec un faux chemin est refusé.
  -- Club (demande du propriétaire, déc. 2026) : plusieurs personnes partagent l'espace club, la pièce n'est plus
  -- demandée. Le compte club reste en attente jusqu'à la validation manuelle par l'équipe (role_lecture = club_attente).
  -- Si un club envoie quand même une pièce, elle est contrôlée comme avant.
  if v_role = 'club' and v_piece is null and v_piece_type is null then
    null;
  elsif v_piece_type is null
     or v_piece_type not in ('carte_identite', 'passeport', 'permis', 'titre_sejour', 'recepisse',
                             'acte_naissance', 'carte_consulaire', 'autre')
     or v_piece is null
     or v_piece !~ '^[0-9a-f-]{36}[.](jpg|png|webp|pdf)$'
     or not exists (select 1 from storage.objects o where o.bucket_id = 'identites' and o.name = v_piece)
     or public.piece_deja_utilisee(v_piece) then
    raise exception 'piece_identite_requise' using errcode = 'P0001';
  end if;

  if v_pays is not null and v_pays !~ '^[A-Z]{2}$' then
    raise exception 'pays_invalide' using errcode = 'P0001';
  end if;
  if v_langue !~ '^[a-z]{2}$' then
    v_langue := 'fr';
  end if;

  insert into public.comptes (
    id, email, role, date_naissance, pays, langue,
    cgu_acceptees_le, cgu_version, consentement_le, consentement_version
  ) values (
    new.id, lower(new.email), v_role::public.role_compte, v_naissance, v_pays, v_langue,
    now(), v_cgu_version,
    case when v_role = 'joueur' then now() end,
    case when v_role = 'joueur' then v_consent_version end
  );

  if v_role = 'joueur' then
    insert into public.joueurs (id, prenom, nom, piece_identite_chemin, piece_identite_type, piece_identite_le)
    values (new.id, v_prenom, v_nom, v_piece, v_piece_type, now());
  elsif v_role = 'agent' then
    insert into public.agents (id, prenom, nom, pays, agence, numero_licence, piece_identite_chemin, piece_identite_type, piece_identite_le)
    values (new.id, v_prenom, v_nom, v_pays, v_agence, v_licence, v_piece, v_piece_type, now());
  else
    insert into public.clubs (id, nom_club, pays, piece_identite_chemin, piece_identite_type, piece_identite_le)
    values (new.id, v_nom_club, v_pays, v_piece, v_piece_type, now());
  end if;

  return new;
end $function$
;

CREATE OR REPLACE FUNCTION public.peut_voir_fiche(p_joueur uuid)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select case public.role_lecture()
    when 'admin' then true
    when 'joueur' then auth.uid() = p_joueur
    when 'agent' then public.joueur_visible(p_joueur)
    -- Club validé : fiche complète et vidéos de tout joueur visible ; les coordonnées restent sur demande (lire_coordonnees).
    when 'club' then public.joueur_visible(p_joueur)
    else false
  end
$function$
;

CREATE OR REPLACE FUNCTION public.autoriser_telechargement_video(p_uid text)
 RETURNS text
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_joueur uuid;
begin
  if not (public.est_agent_actif() or public.role_lecture() = 'club') then
    raise exception 'refuse_role' using errcode = 'P0001';
  end if;
  select m.joueur_id into v_joueur from public.joueurs_medias m where m.cloudflare_uid = p_uid and m.etat = 'pret';
  if v_joueur is null or (public.role_lecture() <> 'admin' and not public.joueur_visible(v_joueur)) then
    raise exception 'introuvable' using errcode = 'P0001';
  end if;
  -- Même vidéo redemandée dans les 15 minutes (page « préparation en cours » qui se recharge) : pas recomptée.
  if exists (select 1 from public.journal_telechargements
             where compte_id = auth.uid() and video_uid = p_uid and cree_le > now() - interval '15 minutes') then
    return p_uid;
  end if;
  if (select count(*) from public.journal_telechargements
      where compte_id = auth.uid() and cree_le > now() - interval '24 hours') >= 60 then
    raise exception 'limite_telechargements' using errcode = 'P0001';
  end if;
  insert into public.journal_telechargements (compte_id, joueur_id, video_uid) values (auth.uid(), v_joueur, p_uid);
  return p_uid;
end $function$
;
