# Thème vidéo FOOTPRO

**C'est le style officiel de toutes les vidéos FOOTPRO, choisi par le propriétaire le 27/12/2026.** Il remplace l'ancien style (fonds bleu nuit). Quand il envoie une vidéo et demande « un montage à notre image », on applique ce thème sans reposer la question.

![Scènes](exemples/scenes.jpg)

## Le style

| Élément | Règle |
|---|---|
| Décor des scènes | Mur clair en plâtre `ressources/mur.png` (221,214,205), ombres de fenêtre douces qui glissent lentement, léger zoom avant |
| Objets | Papier réel : grain, bord irrégulier, légère rotation (1 à 3°), ombre portée en bas à droite, punaise bleue |
| Arrivée d'un objet | Un peu plus grand, puis plaqué au mur en 0,2 s, avec un petit rebond |
| Couleurs | Encre (17,24,44), papier (250,247,241), **bleu (20,92,235) réservé au mot ou à l'objet important** |
| Polices | Inter Display ExtraBold (titres), Inter SemiBold (petites lignes), Instrument Serif italique (grand mot) |
| Sous-titres | 2 lignes centrées, y = 1452 et 1592 sur 1920. Sur le mur : encre, mot fort en bleu. Sur la vidéo : blanc avec ombre douce |
| Quand il parle | Un grand mot bleu passe **derrière sa tête** ; boutons « Postuler », « S'abonner », carte DM |
| Fin | Mur, emblème, FOOT (encre) + PRO (bleu), footpro.site, environ 2,5 s |
| Sons | Discrets (volume 0,3) : papier, punaise, feutre, clic |

## Idées de scènes déjà prêtes

- calendrier dont la page tombe (date, mercato) ;
- vraies annonces du site punaisées une par une ;
- carte pliée, épingle sur le pays, étiquette avec drapeau, vraie annonce ;
- fiches des agents ;
- annonce imprimée avec bouton entouré au feutre ;
- mois coché au feutre et étiquette « 0 € » ;
- dans `outils/animations.py` : mur qui se déchire sur une vidéo, photos distribuées comme des cartes, vidéos de stades punaisées une par une, réseau relié par un fil bleu, compteurs, puzzle, page qui se déroule, tableau tactique, annonce tamponnée avec candidatures, dossier du joueur qui s'ouvre.

Varier les animations d'une vidéo à l'autre, et glisser ses propres passages vidéo dans les scènes.

## Règles à toujours respecter

- **Voix fluide** : réduire les blancs sans couper de mot, puis retranscrire le résultat pour vérifier.
- **Ne pas toucher à son image** : ni couleurs, ni zoom, ni changement de taille, ni voile sombre.
- Vidéo debout, plein écran. Placer les scènes sur les collages pour les cacher.
- Montrer de vraies pages du site, jamais de fausses annonces. Vérifier que l'annonce est encore ouverte.
- Ne jamais dire « sans carte » : c'est faux pour les Européens.
- Prévenir quand des noms de personnes apparaissent.
- Ne jamais mettre dans ce dépôt (public) ses vidéos, sa voix ou des captures avec des noms.
- Pas de pellicules de film : le propriétaire préfère les photos punaisées, dans le style papier du thème.
- Livrer la vidéo et une image de couverture.

## Fabriquer une vidéo

Dans un dossier de travail **hors du dépôt**, copier `outils/*` et `ressources/*`, créer `mask/` et `seg/`, et télécharger le détourage : `https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx` sous le nom `modnet.onnx`. Il faut ffmpeg, Pillow, numpy, onnxruntime, faster-whisper et la police Inter.

1. Extraire le son : `a.wav`, mono 16 kHz. `tr.py` donne les mots, `gaps.py` les blancs.
2. Remplir `G` et `S` dans `coupe.py`, puis `python3 coupe.py video.mp4`.
3. Adapter les tranches `P` de `base.py`, puis le lancer : `base.mkv` (image d'origine) et `voix.wav`.
4. `node cap.cjs` : captures des pages du site.
5. Adapter `montage.py` (`FB`, `FIN`, `SC`, `MOTS`, `SUB`, `FORT`, scènes).
6. Réduire `base.mkv` en `petit.mkv` (576×1024), puis `mk.py 0` à `mk.py 3` pour le détourage. `tete.json` (centre de la tête par image) est facultatif.
7. `python3 montage.py ap 1.2 5.0 …` crée des aperçus à regarder.
8. `son.py`, `fin.sh`, puis contrôles `ver.py` (voix) et `vq.py` (image), et enfin `couv.py`.

Les réglages actuels sont ceux d'une source 720×1280, 30 images/s, SDR (bt709). Pour une source HDR ou d'une autre taille, adapter `w0,h0`, `base.py` et `fin.sh`.
