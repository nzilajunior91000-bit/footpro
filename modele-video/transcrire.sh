#!/usr/bin/env bash
# Transcription mot par mot (avec le temps de chaque mot) par ElevenLabs. Usage : ./transcrire.sh ma-video.mp4
# Résultat : mots.json (chaque mot avec son début et sa fin) : sert à remplir « phrases » dans config.json.
set -e
ffmpeg -v error -y -i "$1" -vn -ac 1 -ar 16000 /tmp/voix.wav
curl -s -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: ${ELEVENLABS_API_KEY:?clé ElevenLabs manquante}" \
  -F model_id=scribe_v1 -F language_code=fra -F timestamps_granularity=word -F file=@/tmp/voix.wav > mots.json
python3 -c "import json;d=json.load(open('mots.json'));print(' '.join(f\"{w['text']}@{w['start']:.2f}\" for w in d['words'] if w['type']=='word'))"
