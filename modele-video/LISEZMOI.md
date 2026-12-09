# Modèle vidéo FOOTPRO

Le style de la vidéo d'annonce App Store, réutilisable pour une nouvelle vidéo.

- La qualité d'origine est gardée : la vidéo HDR de l'iPhone reste en HDR, sans zoom.
- Un grand mot-clé en italique bleu passe **derrière** la personne, avec la petite phrase au-dessus.
- Des captures du site flottent à côté de la personne, et des pastilles blanches s'affichent devant elle.
- Pour le son : la voix seule, sans musique, avec des effets discrets et un écho sur le dernier mot.

Rendu « caméra » : l'arrière-plan est légèrement flouté comme avec un objectif pro, le bruit du téléphone est nettoyé, la personne est plus nette, et la vidéo est encodée une seule fois en HEVC 10 bits HDR. Réglages possibles dans `config.json`, rubrique `"qualite"` : `flou_fond` (3 par défaut, 0 = pas de flou), `marge` (18 pixels protégés autour de la personne), `nettete` (0,6), `debruitage` (true) et `crf` (16 ; plus petit = plus lourd et plus fidèle).

Exemple fini : `../videos/footpro-app-store-v3.mp4`.

## Il faut

- `ffmpeg`
- Python 3 avec `numpy`, `pillow` et `onnxruntime`
- Pour les captures du site : `node` avec Playwright

## Étapes

1. **Transcrire la voix**, pour avoir le temps de chaque mot :
   `ELEVENLABS_API_KEY=... ./transcrire.sh ma-video.mp4`
   Le résultat va dans `mots.json`. `exemple-mots.json` est celui de la première vidéo.
2. **Remplir `config.json`** en partant de `config-exemple.json`. Tous les temps sont en secondes.
   - `phrases` : `[début, fin, petite phrase, mot-clé, moment où le mot-clé est dit]`
   - `heros_devant` : les mots-clés à mettre devant la personne plutôt que derrière, quand ils sont trop courts.
   - `cartes` : `[début, fin, capture, étiquette, côté "g"/"d", défilement true/false]`. Les captures sont dans `captures/`.
   - `pastilles` : `[début, fin, texte, icône ("icone" = logo FOOTPRO, ou un emoji), bouton, hauteur]`
   - `postuler` : `[poste, apparition, clic, fin]`. Une pastille « Postuler » apparaît, puis devient « ✓ Envoyée ».
   - `mots_cotes` : `[texte, début, fin, côté, hauteur]`, pour des pastilles à gauche ou à droite.
   - `echo` : `[début, fin]` du mot à faire résonner.
   - `sons` : `[effet, instant, volume]`. Les effets disponibles sont dans `sfx/`.
3. **Mettre à jour les captures du site** si besoin : `node captures.cjs`.
4. **Découper la personne** (une seule fois par vidéo, environ 3 minutes) : `python3 decoupe.py config.json`
5. **Vérifier quelques instants** : `python3 modele.py config.json 3.5 10.2`. Cela crée des `apercu_*.jpg`.
6. **Rendu complet** : `python3 modele.py config.json`, puis `python3 son.py config.json`.
   La vidéo finale est le fichier indiqué dans `sortie`.

Polices : Playfair Display et Bebas Neue, sous licence libre OFL (`polices/`). Le modèle de découpage RVM est téléchargé automatiquement la première fois.
