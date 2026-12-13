"""Son : la voix d'origine seule (pas de musique), effets discrets, écho sur le dernier mot, puis assemblage final.
Usage : python3 son.py config.json   (après modele.py, qui a créé image_seule.mp4)"""
import json, os, subprocess, sys
CONF = json.load(open(sys.argv[1])); SRC = CONF['video']; FIN = CONF['fin']
ICI = os.path.dirname(os.path.abspath(__file__))
SONS = CONF.get('sons', [])
ent = ['-i', CONF.get('voix', SRC)] + sum([['-i', os.path.join(ICI, 'sfx', f'{n}.mp3')] for n, _, _ in SONS], [])
f = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={FIN},asplit=2[v][ve]"]
entrees = '[v]'
if CONF.get('echo'):
    a, b = CONF['echo']
    f.append(f"[ve]atrim={a}:{b},asetpts=PTS-STARTPTS,apad=pad_dur=2,aecho=0.8:0.7:280|560|840:0.45|0.28|0.16,afade=t=out:st=1.2:d=1.6,adelay={int(a*1000)}|{int(a*1000)},volume=0.8[e]")
    entrees += '[e]'
else:
    f.append('[ve]anullsink')
for i, (n, t, vol) in enumerate(SONS):
    ms = int(t * 1000)
    f.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{i}]"); entrees += f'[s{i}]'
n = entrees.count('[')
f.append(f"{entrees}amix=inputs={n}:normalize=0:duration=longest,atrim=0:{FIN},loudnorm=I=-14:TP=-1.0:LRA=11[out]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-filter_complex', ';'.join(f), '-map', '[out]', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', 'son.m4a'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'image_seule.mp4', '-i', 'son.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', CONF.get('sortie', 'resultat.mp4')], check=True)
print('vidéo prête :', CONF.get('sortie', 'resultat.mp4'))
