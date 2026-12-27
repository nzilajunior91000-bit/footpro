import json,subprocess,numpy as np
C=json.load(open('coupes.json'));V=C['v'];A=C['a']
f="[0:v]fps=30,scale=in_color_matrix=bt709:in_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,setsar=1,format=gbrp12le,split=%d%s;"%(len(V),''.join(f'[i{k}]' for k in range(len(V))))
f+=''.join(f"[i{k}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}];" for k,(a,b) in enumerate(V))
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',C['f'],'-ac','1','-ar','16000','-f','s16le','-']),np.int16)/32768.
def niv(a,b):
    y=x[int(a*16000):int(b*16000)];n=320;e=np.array([20*np.log10(np.sqrt((y[i:i+n]**2).mean())+1e-6) for i in range(0,len(y)-n,n)]);return np.percentile(e,80)
P=[0,1.65,4.16,8.0,11.7,16.9,21.1,24.9,29.5,30.6];L=[niv(a,b) for a,b in zip(P,P[1:])];m=max(L);print([round(float(q),1) for q in L])
g=[(a,b,round(min(4,(np.median(L)-q)*.8),1)) for a,b,q in zip(P,P[1:],L)]
f+="[0:a]aresample=48000,"+','.join(f"volume={d}dB:enable='between(t,{a},{b})'" for a,b,d in g)+",asplit=%d%s;"%(len(A),''.join(f'[j{k}]' for k in range(len(A))))
f+=''.join(f"[j{k}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.02:.4f}:d=0.02[a{k}];" for k,(a,b) in enumerate(A))
f+=''.join(f'[v{k}]' for k in range(len(V)))+f"concat=n={len(V)}:v=1:a=0[v];"+''.join(f'[a{k}]' for k in range(len(A)))+f"concat=n={len(A)}:v=0:a=1,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=140:makeup=3dB,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[a]"
subprocess.run(['ffmpeg','-v','error','-y','-i',C['f'],'-filter_complex',f,'-map','[v]','-c:v','ffv1','-level','3','-pix_fmt','gbrp12le','base.mkv','-map','[a]','voix.wav'],check=True)
