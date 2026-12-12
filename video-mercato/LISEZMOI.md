# Vidéo « Bientôt sur l'App Store – Mercato » (40 s, 9:16)

- `assets/index.html` : l'animation (vraies cartes de footpro.site dans `assets/`), timing calé sur la voix (`assets/data.js`).
- `tts2.py` : voix off ElevenLabs avec la voix clonée du présentateur (modèle eleven_v3) ; `python3 mix.py clone_v3.mp3 timing2.json` : mixage voix + effets.
- `render.cjs` : rendu des images (`node render.cjs`, ou `node render.cjs stills 2.5 10` pour des aperçus).
- `audio.wav` : voix + effets discrets (sans musique), à −14 LUFS.
- Assemblage : `ffmpeg -i video.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest sortie.mp4`
