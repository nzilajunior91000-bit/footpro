import json,re,subprocess,sys
VOF=sys.argv[1]; T=json.load(open(sys.argv[2])); cuts,offs=T['cuts'],T['offs']
VO=json.loads(open('assets/data.js').read()[len('window.VO='):-1])
def W(word,frm=0):
    for w,a,b,k in VO:
        if a>=frm and re.sub(r"[^\w']","",w.lower())==word: return a
    raise Exception(word)
SC=[0,3.3,7.4,13.4,20.0,26.8,30.8]
tp=W('postuler',7.4); tl=W('tout',13.4); tv=W('vidéo',20); tm=W('mercato',3.3); tm2=W('mercato',30.8); tsite=W('site',30.8)
ev=[('whoosh',c-0.12,0.22) for c in SC[1:]]
ev+=[('pop',0.05,0.35),('pop',0.22,0.35),('pop',0.39,0.35),('stamp',W('store')-0.35,0.3),('stamp',tm-0.08,0.45),('pop',W('ouvrir',3.3)-0.25,0.25),('swoosh',W('opportunités',7.4)+0.1,0.2)]
for ta in [tp-.15,tp+.75,tp+1.45]: ev+=[('tap',ta,0.4),('ding',ta+0.12,0.16)]
ev+=[('swoosh',W('agent',13.4)-0.2,0.2),('swoosh',W('club',13.4)-0.05,0.2),('stamp',tl-0.15,0.35),('pop',W('parcours',20)-0.05,0.25),('pop',W('stats',20)-0.05,0.25),('swoosh',tv+0.2,0.3),('tap',tv+0.9,0.35),('stamp',W('joueurs',26.8)-0.12,0.35),('stamp',W('ne',30.8)-0.1,0.3),('stamp',tm2-0.1,0.4),('tap',tsite+0.1,0.4),('ding',tsite+0.2,0.2),('boom',36.35,0.3)]
args=['ffmpeg','-y','-v','error'];fc=[];n=0
for i in range(7):
    d=cuts[i+1]-cuts[i]; args+=['-ss',str(cuts[i]),'-t',str(d),'-i',VOF]
    fc.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={d-0.04:.3f}:d=0.04,adelay={int(offs[i]*1000)}:all=1[v{n}]"); n+=1
nv=n
for name,t,vol in ev:
    args+=['-i',f'sfx/{name}.mp3']; fc.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={vol},adelay={int(max(0,t)*1000)}:all=1[e{n}]"); n+=1
fc.append(''.join(f'[v{i}]' for i in range(nv))+f"amix=inputs={nv}:normalize=0,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.6[voc]")
fc.append(''.join(f'[e{i}]' for i in range(nv,n))+f"amix=inputs={n-nv}:normalize=0[sfx]")
fc.append("[voc][sfx]amix=inputs=2:normalize=0,apad,atrim=0:40,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
args+=['-filter_complex',';'.join(fc),'-map','[a]','-ar','48000','-c:a','pcm_s16le','audio.wav']
subprocess.run(args,check=True); print('audio ok')
