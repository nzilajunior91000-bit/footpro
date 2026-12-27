import wave,numpy as np,json
w=wave.open('a.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
n=160;e=np.array([20*np.log10(np.sqrt((a[i:i+n]**2).mean())+1e-6) for i in range(0,len(a)-n,n)])
mots=json.load(open('mots.json'))
o=None
for i,v in enumerate(list(e)+[0]):
    if v<-48 and o is None:o=i
    if v>=-48 and o is not None:
        if i-o>=13:
            c=(o+i)/200;av=[m[2] for m in mots if m[0]<c][-1:];ap=[m[2] for m in mots if m[0]>=c-.12][:1];print(f'{o/100:.2f}-{i/100:.2f} ({(i-o)/100:.2f}) {av}{ap}')
        o=None
for p,q in ():
    x=e[int(p*100):int(q*100)];print(p,'niveau voix',round(float(np.percentile(x,85)),1))
