import json,re,subprocess,sys
VOF=sys.argv[1]; T=json.load(open(sys.argv[2])); SC=T['SC']; OFF=T['OFF']; TEND=T['TEND']
VO=json.loads(open('assets/data.js').read().split(';window.SC=')[0][len('window.VO='):])
def W(word,frm=0):
    for w,a,b,k in VO:
        if a>=frm and re.sub(r"[^\w']","",w.lower())==word: return a
    raise Exception(word)
tp=W('postuler',SC[2]); tl=W('tout',SC[3]); tv=W('vidéo',SC[4]); tm=W('mercato',SC[1]); tm2=W('mercato',SC[6]); tsite=W('site',SC[6])
ev=[('whoosh',c-0.12,0.18) for c in SC[1:7]]
ev+=[('pop',0.05,0.3),('pop',0.22,0.3),('pop',0.39,0.3),('stamp',W('store')-0.35,0.25),('stamp',tm-0.08,0.35),('pop',W('ouvrir',SC[1])-0.25,0.2),('swoosh',W('opportunités',SC[2])+0.1,0.18)]
for ta in [tp-.15,tp+.75,tp+1.45]: ev+=[('tap',ta,0.3),('ding',ta+0.12,0.13)]
ev+=[('swoosh',W('agent',SC[3])-0.2,0.18),('swoosh',W('club',SC[3])-0.05,0.18),('stamp',tl-0.15,0.3),('pop',W('parcours',SC[4])-0.05,0.2),('pop',W('stats',SC[4])-0.05,0.2),('swoosh',tv-0.15,0.25),
     ('stamp',W('joueurs',SC[5])-0.12,0.3),('stamp',W('ne',SC[6])-0.1,0.25),('stamp',tm2-0.1,0.3),('tap',tsite+0.1,0.3),('ding',tsite+0.2,0.18),('boom',TEND,0.3)]
SFX=sys.argv[3] if len(sys.argv)>3 else 'sfx'
args=['ffmpeg','-y','-v','error','-i',VOF];fc=[f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={int(OFF*1000)}:all=1,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.6[voc]"];n=1
for name,t,vol in ev:
    args+=['-i',f'{SFX}/{name}.mp3']; fc.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={vol},adelay={int(max(0,t)*1000)}:all=1[e{n}]"); n+=1
fc.append(''.join(f'[e{i}]' for i in range(1,n))+f"amix=inputs={n-1}:normalize=0[sfx]")
fc.append("[voc][sfx]amix=inputs=2:normalize=0,apad,atrim=0:40,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
args+=['-filter_complex',';'.join(fc),'-map','[a]','-ar','48000','-c:a','pcm_s16le','audio.wav']
subprocess.run(args,check=True); print('audio ok')
