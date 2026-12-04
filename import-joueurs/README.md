# Import des joueurs pros et semi-pros d'Europe (API-Football)

Fiches « gérées par FootPro », non revendiquées, marquées `joueurs.importe_le` et `joueurs.api_football_id`.
Majeurs uniquement, sans photo, sans coordonnées. Exclues des automatismes (rapport hebdo, flux « nouveaux
joueurs », recherches automatiques Transfermarkt / API-Football, « À découvrir ») et classées après les inscrits.

1. `python3 collecte.py` : télécharge les joueurs des championnats de `keep.json` dans `raw/` (reprenable,
   s'arrête en laissant `MARGE` requêtes au site ; 3 requêtes en parallèle, sous la limite de 300/min).
2. `python3 charge.py --sec` : bilan sans rien écrire ; `python3 charge.py` : crée les fiches par lots de 250.
   Les joueurs déjà présents (même identifiant API, ou même prénom + nom + date de naissance) sont ignorés.

Le dossier `migrations/` contient les changements de base appliqués le 04/12/2026 (déjà en production).

## Statistiques
`python3 stats.py raw` : relie les fiches importées à API-Football (liens « confirmés », exclus des synchros de nuit
par la migration 4) et charge leurs stats dans `joueurs_stats_api`. Pour une saison passée :
`DOSSIER=raw_prev LISTE=keep_prev.json python3 collecte.py` puis `python3 stats.py raw_prev --carriere`.

## Logos des clubs
Le site trouve un logo par nom de club + pays (liste Wikidata intégrée au site, plus les logos ajoutés en admin).
`logos/match.py` reproduit exactement cette règle ; `logos/plan2.json` est la liste des noms de clubs réécrits
(vérifiés un par un) pour qu'ils tombent sur leur logo. `stats.py` applique ces mêmes noms aux nouvelles lignes de carrière.
