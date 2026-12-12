import json,urllib.request,base64,sys
voice,out,model,stab,style=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5])
text=("Les gars, FOOTPRO arrive très bientôt sur l'App Store ! "
"Et ça tombe bien, parce que le mercato va bientôt ouvrir. "
"Les opportunités vont arriver, et tu pourras postuler directement depuis l'appli. "
"Tu cherches un agent ? Un club ? Agents vérifiés, clubs partenaires : tout est là. "
"Et surtout, t'auras ton profil complet : ton parcours, tes stats, et ta vidéo. "
"Y'a déjà des dizaines de joueurs sur FOOTPRO. "
"Alors ne rate pas le mercato. Crée ton profil dès maintenant sur footpro point site.")
vs={"stability":stab,"similarity_boost":0.9,"style":style,"use_speaker_boost":True}
body=json.dumps({"text":text,"model_id":model,"language_code":"fr","voice_settings":vs}).encode()
r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps",data=body,headers={"xi-api-key":"x","Content-Type":"application/json","User-Agent":"curl/8"})
d=json.load(urllib.request.urlopen(r))
open(out+'.mp3','wb').write(base64.b64decode(d['audio_base64']))
json.dump(d['alignment'],open(out+'.json','w'),ensure_ascii=False)
