import json,urllib.request,base64,sys
voice=sys.argv[1]; out=sys.argv[2]
text=("FOOTPRO arrive très bientôt sur l'App Store ! "
"Et ça tombe bien… le mercato va bientôt ouvrir. "
"Les opportunités vont arriver, et tu pourras y postuler directement, depuis l'appli. "
"Tu cherches un agent ? Un club ? Agents vérifiés, clubs partenaires : tout est là. "
"Et surtout, ton profil complet : ton parcours, tes stats… et ta vidéo. "
"Des dizaines de joueurs sont déjà sur FOOTPRO. "
"Ne rate pas le mercato. Crée ton profil dès maintenant, sur footpro point site.")
body=json.dumps({"text":text,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.4,"similarity_boost":0.8,"style":0.45,"use_speaker_boost":True,"speed":1.05}}).encode()
r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps",data=body,headers={"xi-api-key":"x","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(r))
open(out+'.mp3','wb').write(base64.b64decode(d['audio_base64']))
json.dump(d['alignment'],open(out+'.json','w'),ensure_ascii=False)
