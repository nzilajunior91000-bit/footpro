# Vidéo « Bientôt sur l'App Store – Mercato » (40 s, 9:16)

- `tts3.py` : voix off en une seule prise continue (voix clonée du présentateur, ElevenLabs eleven_v3) → `take2.mp3` + `take2.json`.
- `assets/data.js` : temps de chaque mot et découpage des scènes, calés sur la voix.
- `python3 mix3.py take2.mp3 timing3.json` : mixage voix + effets discrets (sans musique) → `audio.wav`.
- `./prep_clip.sh video-du-joueur.mp4 12.5 "Prénom Nom" "Poste · Club"` : met 3,6 s d'une vraie vidéo de joueur dans le lecteur de la scène « profil complet ». Sans clip, le lecteur montre la photo.
- `node render.cjs` → `video.mp4`, puis `ffmpeg -i video.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest sortie.mp4`.
